import math
from typing import List, Dict

class CampusBuildingMetrics:
    def __init__(self, building_id: str, name: str, area_sqm: float, students_count: int):
        self.building_id = building_id
        self.name = name
        self.area_sqm = area_sqm
        self.students_count = students_count
        self.monthly_electricity_kwh = area_sqm * 14.5
        self.monthly_waste_kg = students_count * 3.2
        self.sorted_waste_ratio = 0.25
        self.has_fandomat = False
        self.has_led_lighting = False
        self.has_battery_box = False

    def calculate_monthly_co2_kg(self) -> float:
        energy_factor = 0.68 if self.has_led_lighting else 1.0
        co2_energy = (self.monthly_electricity_kwh * energy_factor) * 0.42
        co2_waste = (self.monthly_waste_kg * (1.0 - self.sorted_waste_ratio)) * 1.15
        return round(co2_energy + co2_waste, 2)

    def apply_modernization(self, initiative_code: str) -> Dict[str, float]:
        before_co2 = self.calculate_monthly_co2_kg()
        cost = 0.0
        if initiative_code == "LED_UPGRADE" and not self.has_led_lighting:
            self.has_led_lighting = True
            cost = self.area_sqm * 45.0
        elif initiative_code == "INSTALL_FANDOMAT" and not self.has_fandomat:
            self.has_fandomat = True
            self.sorted_waste_ratio = min(0.85, self.sorted_waste_ratio + 0.22)
            cost = 85000.0
        elif initiative_code == "BATTERY_POINT" and not self.has_battery_box:
            self.has_battery_box = True
            self.sorted_waste_ratio = min(0.90, self.sorted_waste_ratio + 0.08)
            cost = 12000.0
        after_co2 = self.calculate_monthly_co2_kg()
        return {"cost": cost, "co2_saved_monthly": round(before_co2 - after_co2, 2), "new_co2_monthly": after_co2}

class EcoAnalyticsEngine:
    def __init__(self):
        self.buildings = [
            CampusBuildingMetrics("MAIN", "Главный учебный корпус", 12400.0, 2800),
            CampusBuildingMetrics("LABS", "Лабораторный корпус ИТ", 4200.0, 950),
            CampusBuildingMetrics("LIB", "Библиотечный центр", 3100.0, 620),
            CampusBuildingMetrics("SPORT", "Спортивный комплекс", 2800.0, 480),
        ]

    def get_total_campus_co2(self) -> float:
        return round(sum(b.calculate_monthly_co2_kg() for b in self.buildings), 2)

    def forecast_annual_impact(self, tariff: float = 6.4) -> Dict[str, float]:
        annual_co2_tons = (self.get_total_campus_co2() * 12.0) / 1000.0
        saved_kwh = sum(b.monthly_electricity_kwh * 12.0 * (0.32 if b.has_led_lighting else 0.0) for b in self.buildings)
        return {
            "annual_co2_tons": round(annual_co2_tons, 2),
            "saved_kwh": round(saved_kwh, 1),
            "saved_rub": round(saved_kwh * tariff, 2),
            "trees_offset": float(math.ceil(annual_co2_tons * 45.0)),
        }

    def calculate_student_esg_index(self, scores: List[int], accuracy: float, sim_decisions: int) -> float:
        if not scores:
            return 0.0
        norm_score = min(100.0, ((sum(scores) / len(scores)) / 250.0) * 100.0)
        raw = (norm_score * 0.45) + (max(0.0, min(100.0, accuracy)) * 0.40) + min(20.0, sim_decisions * 2.5)
        return round(min(100.0, raw), 2)
