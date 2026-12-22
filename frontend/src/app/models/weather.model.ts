export interface Alert {
  descricao: string;
  severidade: string;
  data_inicio: string;
  hora_inicio: string;
  data_fim: string;
  hora_fim: string;
  instrucoes: string;
}

export interface WeatherResponse {
  cep: string;
  cidade: string;
  uf: string;
  temperatura: number;
  chance_chuva: number;
  alertas: Alert[];
}
