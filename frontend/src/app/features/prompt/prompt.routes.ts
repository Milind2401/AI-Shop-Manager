import { Routes } from '@angular/router';

export const promptRoutes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./prompt-input/prompt-input.component').then(m => m.PromptInputComponent)
  }
];
