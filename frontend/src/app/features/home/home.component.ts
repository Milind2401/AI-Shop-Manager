import { Component } from '@angular/core';

@Component({
  selector: 'app-home',
  standalone: true,
  template: `
    <section class="home">
      <p>Welcome to AI Shop Manager.</p>
    </section>
  `,
  styles: [`
    .home {
      padding: 2rem 1.5rem;
    }
  `]
})
export class HomeComponent {}
