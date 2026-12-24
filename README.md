# Casa de Sá

Site da Casa de Sá, alojamento local em Covide, Gerês (AL n.º 174389/AL).

- `index.html`: o site.
- `availability.json`: dias ocupados, lidos do calendário do Airbnb.
- `.github/workflows/calendar.yml`: atualiza `availability.json` de 4 em 4 horas. Precisa do segredo `AIRBNB_ICAL` com o link de exportação do calendário do Airbnb.
