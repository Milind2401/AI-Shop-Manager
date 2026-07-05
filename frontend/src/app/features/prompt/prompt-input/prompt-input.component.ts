import { Component } from '@angular/core';

@Component({
  selector: 'app-prompt-input',
  standalone: true,
  template: `
    <section class="prompt-input">
      <h2>Shop command</h2>
      <p>Type or speak what you want to do.</p>
      <!-- TODO: wire PromptService.submit() -->
    </section>
  `
})
export class PromptInputComponent {}
