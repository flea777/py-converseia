import csv
from datetime import datetime

json_input = [
    "08:00",
    "08:30",
    "09:00",
    "09:30",
    "10:00"
]

date_reference = datetime(2026, 3, 5)

with open("free_slots.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    
    writer.writerow(["Data", "Horário Livre"])
    
    for horario in json_input:
        writer.writerow([date_reference.strftime("%d/%m/%Y"), horario])

print("Arquivo 'free_slots.csv' gerado com sucesso!")