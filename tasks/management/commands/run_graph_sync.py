import os
import time

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from neo4j import GraphDatabase

from tasks.models import GraphSyncEvent, Task


def sync_task(tx, task_id, task_data):
    if task_data is None:
        # Task delete ho gaya ya ab kisi user ko assigned nahi hai.
        tx.run(
            """
            MATCH (t:TaskAppTask {django_id: $task_id})
            DETACH DELETE t
            """,
            task_id=task_id,
        ).consume()
        return

    # Task ko current user ke saath sync karo.
    tx.run(
        """
        MERGE (u:TaskAppUser {django_id: $user_id})
        MERGE (t:TaskAppTask {django_id: $task_id})

        SET t.title = $title,
            t.is_completed = $is_completed,
            t.deadline = $deadline,
            t.assigned_by_label = $assigned_by_label

        WITH u, t
        OPTIONAL MATCH (:TaskAppUser)-[old:HAS_TASK]->(t)
        DELETE old

        MERGE (u)-[:HAS_TASK]->(t)
        """,
        **task_data,
    ).consume()


def sync_user(tx, user_id, exists):
    if exists:
        tx.run(
            """
            MERGE (:TaskAppUser {django_id: $user_id})
            """,
            user_id=user_id,
        ).consume()
    else:
        tx.run(
            """
            MATCH (u:TaskAppUser {django_id: $user_id})
            DETACH DELETE u
            """,
            user_id=user_id,
        ).consume()


class Command(BaseCommand):
    help = "Process Neo4j graph sync events. Run only one worker."

    def add_arguments(self, parser):
        parser.add_argument(
            "--once",
            action="store_true",
            help="Process currently queued events, then exit.",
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

        self.stdout.write(
            "Graph sync worker started. Press Ctrl+C to stop."
        )

        try:
            with GraphDatabase.driver(
                uri,
                auth=(username, password),
                connection_timeout=5,
                max_connection_pool_size=1,
            ) as driver:
                while True:
                    event = GraphSyncEvent.objects.order_by("id").first()

                    if event is None:
                        if options["once"]:
                            self.stdout.write("Queue is empty.")
                            break

                        time.sleep(2)
                        continue

                    try:
                        if event.entity_type == GraphSyncEvent.EntityType.TASK:
                            task = (
                                Task.objects
                                .filter(pk=event.entity_id)
                                .values(
                                    "id",
                                    "user_id",
                                    "title",
                                    "is_completed",
                                    "deadline",
                                    "assigned_by_label",
                                )
                                .first()
                            )

                            task_data = None

                            if task is not None and task["user_id"] is not None:
                                task_data = {
                                    "task_id": task["id"],
                                    "user_id": task["user_id"],
                                    "title": task["title"],
                                    "is_completed": task["is_completed"],
                                    "deadline": (
                                        task["deadline"].isoformat()
                                        if task["deadline"]
                                        else None
                                    ),
                                    "assigned_by_label": task[
                                        "assigned_by_label"
                                    ],
                                }

                            with driver.session(database=database) as session:
                                session.execute_write(
                                    sync_task,
                                    event.entity_id,
                                    task_data,
                                )

                        elif event.entity_type == GraphSyncEvent.EntityType.USER:
                            exists = (
                                get_user_model().objects
                                .filter(pk=event.entity_id)
                                .exists()
                            )

                            with driver.session(database=database) as session:
                                session.execute_write(
                                    sync_user,
                                    event.entity_id,
                                    exists,
                                )

                        else:
                            raise ValueError("Unknown graph event type.")

                        # Neo4j write successful hone ke baad hi event remove.
                        event.delete()

                        self.stdout.write(
                            f"Synced {event.entity_type} ID {event.entity_id}"
                        )

                    except Exception as exc:
                        # Event queue mein rahega, taaki baad mein retry ho.
                        self.stderr.write(
                            "Graph sync failed; event retained. "
                            f"Error type: {type(exc).__name__}"
                        )

                        if options["once"]:
                            raise CommandError(
                                "Sync stopped with a pending event."
                            ) from None

                        time.sleep(5)

        except KeyboardInterrupt:
            self.stdout.write("\nGraph sync worker stopped.")