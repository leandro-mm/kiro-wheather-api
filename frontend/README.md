# Weather CEP — Frontend (Angular 22)

## Requisitos
- Node.js 20+
- Angular CLI 22: `npm install -g @angular/cli@22`

## Instalação

```bash
cd frontend
npm install
```

## Executar

```bash
ng serve
```

A aplicação ficará disponível em `http://localhost:4200`.

> O backend deve estar rodando em `http://localhost:8000` antes de usar o frontend.

## Estrutura

```
src/
├── app/
│   ├── models/
│   │   └── weather.model.ts      # Interfaces de dados
│   ├── services/
│   │   └── weather.service.ts    # Comunicação com a API
│   ├── app.component.ts          # Componente principal (standalone)
│   ├── app.component.html        # Template
│   ├── app.component.scss        # Estilos do componente
│   ├── app.config.ts             # Configuração da aplicação
│   └── app.routes.ts             # Rotas
├── styles.scss                   # Estilos globais e classes de alerta
└── index.html
```

## Cores dos alertas

| Cor | Severidade |
|-----|-----------|
| 🟢 Verde | Fraco / sem classificação |
| 🟡 Amarelo | Moderado |
| 🟠 Laranja | Severo |
| 🔴 Vermelho | Extremo |
