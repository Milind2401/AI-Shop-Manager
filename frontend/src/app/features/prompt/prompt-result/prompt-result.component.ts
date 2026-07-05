import { Component, input } from '@angular/core';
import { PromptResult } from '../../../core/models/prompt.model';

@Component({
  selector: 'app-prompt-result',
  standalone: true,
  template: `
    @if (result(); as r) {
      <section class="prompt-result">
        <p><strong>{{ r.status }}</strong>: {{ r.message }}</p>
      </section>
    }
  `
})
export class PromptResultComponent {
  result = input<PromptResult | null>(null);
}
