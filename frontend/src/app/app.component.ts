import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';

import { MatToolbarModule } from '@angular/material/toolbar';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatDividerModule } from '@angular/material/divider';
import { MatChipsModule } from '@angular/material/chips';

import { WeatherService } from './services/weather.service';
import { WeatherResponse, Alert } from './models/weather.model';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatToolbarModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatDividerModule,
    MatChipsModule,
  ],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss',
})
export class AppComponent {
  private readonly weatherService = inject(WeatherService);

  cepInput = '';
  weather = signal<WeatherResponse | null>(null);
  loading = signal(false);
  errorMsg = signal('');

  search(): void {
    const cep = this.cepInput.trim();
    if (!cep) return;

    this.loading.set(true);
    this.errorMsg.set('');
    this.weather.set(null);

    this.weatherService.getWeather(cep).subscribe({
      next: (data) => {
        this.weather.set(data);
        this.loading.set(false);
      },
      error: (err: HttpErrorResponse) => {
        const detail = err.error?.detail ?? 'Erro ao buscar dados. Verifique o CEP e tente novamente.';
        this.errorMsg.set(detail);
        this.loading.set(false);
      },
    });
  }

  alertClass(alert: Alert): string {
    const sev = (alert.severidade ?? '').toLowerCase();
    if (sev.includes('vermelho') || sev.includes('red')) return 'alert-vermelho';
    if (sev.includes('laranja') || sev.includes('orange')) return 'alert-laranja';
    if (sev.includes('amarelo') || sev.includes('yellow')) return 'alert-amarelo';
    return 'alert-verde';
  }

  alertIcon(alert: Alert): string {
    const sev = (alert.severidade ?? '').toLowerCase();
    if (sev.includes('vermelho') || sev.includes('red')) return 'crisis_alert';
    if (sev.includes('laranja') || sev.includes('orange')) return 'warning';
    if (sev.includes('amarelo') || sev.includes('yellow')) return 'info';
    return 'check_circle';
  }

  formatDate(isoDate: string, hora: string): string {
    if (!isoDate) return '';
    try {
      const d = new Date(isoDate);
      const day = String(d.getUTCDate()).padStart(2, '0');
      const month = String(d.getUTCMonth() + 1).padStart(2, '0');
      const year = d.getUTCFullYear();
      return `${day}/${month}/${year} ${hora}`.trim();
    } catch {
      return isoDate;
    }
  }

  getRainIcon(chance: number): string {
    if (chance >= 70) return 'thunderstorm';
    if (chance >= 40) return 'grain';
    if (chance >= 10) return 'water_drop';
    return 'wb_sunny';
  }
}
