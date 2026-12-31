import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from neo4j import GraphDatabase

from tasks.models import Task


def rebuild_graph(tx, users, tasks):
    # Reserved project labels ke existing graph nodes aur relationships
    # delete hote hain. SQLite ka data affect nahi hota.
    tx.run(
        """
        MATCH (t:TaskAppTask)
        DETACH DELETE t
        """
    ).consume()

    tx.run(
        """
        MATCH (u:TaskAppUser)
        DETACH DELETE u
        """
    ).consume()

    # Django users se Neo4j user nodes banao.
    tx.run(
        """
        UNWIND $users AS user
        CREATE (:TaskAppUser {
            django_id: user.id
        })
        """,
        users=users,
    ).consume()

    # Sirf assigned tasks ke nodes aur relationships banao.
    tx.run(
        """
        UNWIND $tasks AS task
        MATCH (u:TaskAppUser {django_id: task.user_id})
        CREATE (t:TaskAppTask {
            django_id: task.id,
            title: task.title,
            is_completed: task.is_completed,
            deadline: task.deadline,
            assigned_by_label: task.assigned_by_label
        })
        CREATE (u)-[:HAS_TASK]->(t)
        """,
        tasks=tasks,
    ).consume()


class Command(BaseCommand):
    help = (
        "Rebuild the Neo4j user-task graph from SQLite. "
        "Run only while task/user changes and other syncs are stopped."
    )

    def handle(self, *args, **options):
        uri = os.environ.get("NEO4J_URI")
        username = os.environ.get("NEO4J_USERNAME")
        password = os.environ.get("NEO4J_PASSWORD")
        database = os.environ.get("NEO4J_DATABASE", "neo4j")

        if not all([uri, username, password]):
            raise CommandError(
                "Neo4j configuration missing. Check your .env file."
            )

        # SQLite se ek consistent snapshot read karte hain.
        with transaction.atomic():
            users = list(
                get_user_model().objects.order_by("id").values("id")
            )

            task_rows = list(
                Task.objects
                .filter(user__isnull=False)
                .order_by("id")
                .values(
                    "id",
                    "user_id",
                    "title",
                    "is_completed",
                    "deadline",
                    "assigned_by_label",
                )
            )

        # Neo4j mein deadline ko ISO date string ke roop mein rakhenge.
        for task in task_rows:
            if task["deadline"] is not None:
                task["deadline"] = task["deadline"].isoformat()

        try:
            with GraphDatabase.driver(
                uri,
                auth=(username, password),
            ) as driver:
                with driver.session(database=database) as session:
                    session.execute_write(
                        rebuild_graph,
                        users,
                        task_rows,
                    )

        except Exception as exc:
            raise CommandError(
                f"Neo4j rebuild failed. Error type: {type(exc).__name__}"
            ) from None

        self.stdout.write(
            self.style.SUCCESS(
                "Graph rebuild successful. "
                f"Users: {len(users)}, Tasks: {len(task_rows)}"
            )
        )