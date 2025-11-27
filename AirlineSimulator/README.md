# ✈️ Airline Flight Operations & Delay Management Simulator

A complete **OOP-based Airline Operations Simulator** built using **Python** and **Streamlit**, featuring real-time flight scheduling, pilot availability checking, delay prediction, airport resource allocation, and a premium glass-morphism UI.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![OOP](https://img.shields.io/badge/OOP-Design_Patterns-blue)
![Status](https://img.shields.io/badge/Project-Completed-success)

---

## 📌 Table of Contents
- [Project Overview](#project-overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [OOP Concepts Used](#oop-concepts-used)
- [Design Patterns Implemented](#design-patterns-implemented)
- [Dataset Information](#dataset-information)
- [How to Run the Project](#how-to-run-the-project)
- [Future Scope](#future-scope)
- [Author](#author)

---

## 🚀 Project Overview
This system simulates real-world **airline flight operations**, including:

- Scheduling flights  
- Assigning pilots with overlap prevention  
- Allocating runways and gates  
- Managing delays due to weather, emergency, passenger load & baggage  
- Real-time timeline visualization  
- Automatic conflict detection  
- Beautiful **glass UI dashboard** built in Streamlit  

The project showcases strong **Object-Oriented Design**, **Design Patterns**, and clean modular architecture.

---

## ⭐ Features

### 🛫 Flight Operations  
- Load flight schedules from CSV  
- Smart pilot assignment with availability checks  
- Passenger load management  
- Arrival/departure time tracking  

### ⏳ Delay Management System  
Includes multiple delay categories:
- Weather delays (Fog, Rain, Clear)  
- Emergency delays (Medical, Technical)  
- Passenger load delay  
- Baggage-based delay  
- Composite strategy to combine all delays  

### 🛰 Airport Resource Management  
- Gate allocation  
- Runway allocation  
- Automatic conflict detection  
- Real-time Gantt timeline  

### 📊 Visual Dashboard (Streamlit UI)
- Summary metrics  
- Delay breakdown charts  
- Interactive flight table  
- Timeline visualization  
- Logs viewer  

---

## 🧰 Tech Stack

| Component       | Technology |
|----------------|------------|
| Language       | Python 3 |
| Framework      | Streamlit |
| Data           | CSV |
| Visualization  | Altair Charts |
| Architecture   | OOP + Design Patterns |

---

## 📁 Project Structure

```
AirlineSimulator/
│── app.py
│── README.md
│── data/
│   ├── flights.csv
│   ├── pilots.csv
│
│── UML/
│   ├── uml_option2_clean.png
│
│── core/
│   ├── flight.py
│   ├── pilot.py
│   ├── runway.py
│   ├── gate.py
│   ├── delay_strategy.py
│   ├── emergency.py
│   ├── weather.py
│   ├── schedule_manager.py
│   ├── file_handler.py
```

---

---

## 🧠 OOP Concepts Used

### ✔ **Classes & Objects**
Each real-world entity is defined using a separate class:
- Flight  
- Pilot  
- Gate  
- Runway  
- Weather types  
- Delay strategies  

### ✔ **Encapsulation**
Important attributes are controlled via methods rather than exposed.

### ✔ **Inheritance**
Examples:
- `Weather → ClearWeather, FoggyWeather, RainyWeather`  
- `EmergencyEvent → MedicalEmergency, TechnicalEmergency`  
- `DelayStrategy → WeatherDelayStrategy, LoadDelayStrategy`  

### ✔ **Polymorphism**
Each delay strategy provides its own `calculate_delay()`.

### ✔ **Abstraction**
`DelayStrategy` defines a standard interface.

### ✔ **Operator Overloading**
`ScheduleManager.__add__()` merges two schedule managers.

---

## 🧩 Design Patterns Implemented

### 🔹 **Strategy Pattern**
Each delay type is a Strategy implementing `calculate_delay()`.

### 🔹 **Composite Pattern**
`CompositeDelayStrategy` groups multiple strategies together.

### 🔹 **Factory-Style Instantiation**
Weather & emergency objects created dynamically.

### 🔹 **Separation of Concerns**
Backend logic, file handling, models, and UI are independent.

---




##  Dataset Information

###  flights.csv
```
flight_no, origin, destination, departure_time, passengers
AI101, Delhi, Mumbai, 09:30, 180
AI202, Mumbai, Chennai, 13:45, 150
```

###  pilots.csv
```
pilot_id, name, experience
P01, Captain Sharma, 12
P02, Captain Singh, 8
```


---

##  How to Run the Project

### 1️⃣ Install dependencies
```bash
pip install streamlit pandas pillow
```

### 2️⃣ Run the Streamlit app
```bash
streamlit run app.py
```

### 3️⃣ Browser will open automatically  
Navigate to:  
`http://localhost:8501`
### ▶️ Run the App  
👉 <http://127.0.0.1:8501>




---


## UML Class Diagram
![UML Diagram](UML/uml_class_diagram.png)


---

## 🔮 Future Scope
 Machine Learning to predict heavy delays  
 Live weather API integration  
 Real-time flight tracking  
 Dashboard analytics with historical data  
 Crew optimization using AI  
 Passenger load forecasting  

---

##  Author
**Sidak Raj Virdi**  
Thapar Institute of Engineering & Technology  
AIML Department  

---

