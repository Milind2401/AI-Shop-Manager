import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./features/home/home.component').then(m => m.HomeComponent)
  },
  {
    path: 'prompt',
    loadChildren: () =>
      import('./features/prompt/prompt.routes').then(m => m.promptRoutes)
  },
  { path: '**', redirectTo: '' }
];
