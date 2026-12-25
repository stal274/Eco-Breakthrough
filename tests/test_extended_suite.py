import os, shutil
from core.analytics import CampusBuildingMetrics, EcoAnalyticsEngine
from core.eco_knowledge_base import EcoKnowledgeService
from core.report_exporter import PracticeReportExporter

def test_building_modernization():
    b = CampusBuildingMetrics("T1", "Корпус 1", 1000.0, 200)
    before = b.calculate_monthly_co2_kg()
    res = b.apply_modernization("LED_UPGRADE")
    assert res["cost"] == 45000.0
    assert b.calculate_monthly_co2_kg() < before

def test_analytics_and_knowledge_base():
    eng = EcoAnalyticsEngine()
    assert eng.get_total_campus_co2() > 10000.0
    assert 60.0 <= eng.calculate_student_esg_index([180, 210], 88.5, 4) <= 100.0
    kb = EcoKnowledgeService()
    assert len(kb.catalog) >= 140
    assert len(kb.get_by_category("PLASTIC")) >= 30
    assert kb.get_total_potential_co2_saving() > 100.0

def test_exporter():
    exp = PracticeReportExporter(export_dir="tmp_exp")
    try:
        assert os.path.exists(exp.export_sessions_csv("student", [{"id": 1, "score": 150, "eco_rating": 82.0}]))
        assert os.path.exists(exp.export_analytics_json({"co2": 120.5}))
        assert os.path.exists(exp.generate_student_certificate_txt("Плющай Павел Александрович", 449, 89.5))
    finally:
        shutil.rmtree("tmp_exp", ignore_errors=True)
