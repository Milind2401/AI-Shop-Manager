import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { PromptRequest, PromptResult } from '../models/prompt.model';
import { environment } from '../../../environments/environment';

@Injectable({ providedIn: 'root' })
export class PromptService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl ?? '/api';

  submit(request: PromptRequest): Observable<PromptResult> {
    return this.http.post<PromptResult>(`${this.baseUrl}/prompt`, request);
  }
}
