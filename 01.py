from datetime import datetime, timedelta


json_input = [
  {
    "id_agendamento": 101,
    "id_paciente": 55,
    "inicio": "2026-03-05T09:00:00",
    "fim": "2026-03-05T09:30:00",
    "descricao": "Consulta de Rotina"
  },
  {
    "id_agendamento": 102,
    "id_paciente": 0,
    "inicio": "2026-03-05T12:00:00",
    "fim": "2026-03-05T14:00:00",
    "descricao": "ALMOÇO"
  },
  {
    "id_agendamento": 103,
    "id_paciente": 89,
    "inicio": "2026-03-05T15:30:00",
    "fim": "2026-03-05T16:00:00",
    "descricao": "Retorno"
  },
  {
    "id_agendamento": 104,
    "id_paciente": 0,
    "inicio": "2026-03-05T17:00:00",
    "fim": "2026-03-05T18:00:00",
    "descricao": "FECHADA"
  }
]

target_date = datetime(2026, 3, 5)
start_time = target_date.replace(hour=8, minute=0)
end_time = target_date.replace(hour=18, minute=0)

slots = []
current_slot = start_time

while current_slot < end_time:
  slots.append(current_slot)
  current_slot += timedelta(minutes=30)

booked_slots = []

for item in json_input:
    start = datetime.fromisoformat(item["inicio"])
    end = datetime.fromisoformat(item["fim"])
    
    if start.date() != target_date.date():
        continue
    
    if item["id_paciente"] == 0 or item["descricao"] == "FECHADA":
        current_slot = start
        while current_slot < end:
            booked_slots.append(current_slot)
            current_slot += timedelta(minutes=30)
            
free_slots = [slot.strftime("%H:%M") for slot in slots if slot not in booked_slots]
for hour in free_slots:
    print(hour)