import { Component, OnDestroy, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Subscription } from 'rxjs';


interface AssistantResponse {
  reply: string;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
}

interface HistoryResponse {
  messages: ChatMessage[];
}


@Component({
  selector: 'app-assistant',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <main class="assistant-container">
      <div class="assistant-card">
        <div class="assistant-header">
          <div>
            <h1>AI Task Assistant</h1>
            <p>Apne tasks ke baare mein assistant se poochho.</p>
          </div>

          <a class="back-link" routerLink="/">← Back to Dashboard</a>
        </div>

        <div class="chat-area" aria-live="polite">
          @if (historyLoading) {
            <p class="hint">Chat history load ho rahi hai...</p>
          } @else {
            @if (chatMessages.length === 0 && !historyError) {
              <p class="hint">
                Try asking: “Mere pending tasks dikhao”
              </p>
            }

            @for (message of chatMessages; track $index) {
              <div
                class="chat-message"
                [class.user-message]="message.role === 'user'"
                [class.assistant-message]="message.role === 'assistant'"
              >
                <strong>
                  {{ message.role === 'user' ? 'You' : 'Assistant' }}
                </strong>
                <p>{{ message.text }}</p>
              </div>
            }
          }
        </div>

        @if (historyError) {
          <p class="error" role="alert">{{ historyError }}</p>
          <button
            type="button"
            (click)="loadHistory()"
            [disabled]="historyLoading"
          >
            Retry loading history
          </button>
        }

        @if (assistantError) {
          <p class="error" role="alert">{{ assistantError }}</p>
        }

        <form (ngSubmit)="sendMessage()">
          <label for="assistantInput">Your message:</label>

          <textarea
            id="assistantInput"
            name="assistantInput"
            [(ngModel)]="assistantInput"
            maxlength="2000"
            required
            [disabled]="assistantLoading || historyLoading || !!historyError"
            placeholder="Apne tasks ke baare mein poochho..."
          ></textarea>

          <button
            type="submit"
            [disabled]="
              assistantLoading ||
              historyLoading ||
              !!historyError ||
              !assistantInput.trim()
            "
          >
            {{ assistantLoading ? 'Thinking...' : 'Send message' }}
          </button>
        </form>
      </div>
    </main>
  `,
  styles: [`
    .assistant-container {
      max-width: 900px;
      margin: 40px auto;
      padding: 0 20px;
    }

    .assistant-card {
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
    }

    .assistant-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
      flex-wrap: wrap;
      margin-bottom: 24px;
    }

    .assistant-header h1 {
      margin: 0 0 8px;
    }

    .assistant-header p {
      margin: 0;
      color: #64748b;
    }

    .back-link {
      color: #4f46e5;
      text-decoration: none;
      font-weight: 600;
    }

    .back-link:hover {
      text-decoration: underline;
    }

    .chat-area {
      min-height: 180px;
      max-height: 450px;
      overflow-y: auto;
      padding: 16px;
      background: #f8fafc;
      border-radius: 12px;
      margin-bottom: 20px;
    }

    .hint {
      color: #64748b;
    }

    .chat-message {
      padding: 12px 16px;
      border-radius: 12px;
      margin-bottom: 12px;
      overflow-wrap: anywhere;
    }

    .user-message {
      background: #e0e7ff;
    }

    .assistant-message {
      background: #fff;
      border: 1px solid #e5e7eb;
    }

    .chat-message p {
      white-space: pre-wrap;
      margin: 8px 0 0;
    }

    form label {
      display: block;
      margin-bottom: 8px;
      font-weight: 600;
    }

    textarea {
      display: block;
      box-sizing: border-box;
      width: 100%;
      min-height: 90px;
      padding: 12px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      resize: vertical;
      margin-bottom: 12px;
    }

    button {
      background: #4f46e5;
      color: white;
      border: 0;
      border-radius: 8px;
      padding: 10px 18px;
      cursor: pointer;
      font-weight: 600;
    }

    button:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .error {
      color: #b91c1c;
    }
  `]
})
export class AssistantComponent implements OnInit, OnDestroy {
  assistantInput = '';
  assistantLoading = false;
  assistantError = '';

  historyLoading = false;
  historyError = '';
  chatMessages: ChatMessage[] = [];

  private historyRequest?: Subscription;
  private assistantRequest?: Subscription;

  constructor(private http: HttpClient) {}

  ngOnInit(): void {
    this.loadHistory();
  }

  loadHistory(): void {
    this.historyRequest?.unsubscribe();
    this.historyError = '';
    this.historyLoading = true;

    this.historyRequest = this.http.get<HistoryResponse>(
      '/api/assistant/history/'
    ).subscribe({
      next: (response) => {
        this.chatMessages = response.messages;
        this.historyLoading = false;
      },
      error: () => {
        this.historyError = 'Chat history load nahi ho paayi. Retry karo.';
        this.historyLoading = false;
      }
    });
  }

  sendMessage(): void {
    const message = this.assistantInput.trim();

    if (
      !message ||
      this.assistantLoading ||
      this.historyLoading ||
      this.historyError
    ) {
      return;
    }

    this.assistantError = '';
    this.assistantLoading = true;

    this.chatMessages = [
      ...this.chatMessages,
      { role: 'user', text: message }
    ];

    this.assistantInput = '';

    this.assistantRequest = this.http.post<AssistantResponse>(
      '/api/assistant/chat/',
      { message }
    ).subscribe({
      next: (response) => {
        this.chatMessages = [
          ...this.chatMessages,
          { role: 'assistant', text: response.reply }
        ];
        this.assistantLoading = false;
      },
      error: (response) => {
        // Failed request ka message input mein wapas rakho.
        this.chatMessages = this.chatMessages.slice(0, -1);
        this.assistantInput = message;
        this.assistantError =
          response.error?.error || 'Assistant se connection nahi ho paaya.';
        this.assistantLoading = false;
      }
    });
  }

  ngOnDestroy(): void {
    this.historyRequest?.unsubscribe();
    this.assistantRequest?.unsubscribe();
  }
}