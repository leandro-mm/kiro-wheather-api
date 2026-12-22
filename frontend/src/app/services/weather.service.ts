import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { WeatherResponse } from '../models/weather.model';

@Injectable({ providedIn: 'root' })
export class WeatherService {
  private readonly http = inject(HttpClient);
  private readonly apiBase = '/api';

  getWeather(cep: string): Observable<WeatherResponse> {
    const cleanCep = cep.replace('-', '');
    return this.http.get<WeatherResponse>(`${this.apiBase}/weather/${cleanCep}`);
  }
}
