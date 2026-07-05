import { Component } from '@angular/core';

@Component({
  selector: 'app-prompt-confirm',
  standalone: true,
  template: `
    <section class="prompt-confirm">
      <p>Review the parsed action before saving.</p>
      <!-- TODO: confirm / cancel actions -->
    </section>
  `
})
export class PromptConfirmComponent {}
