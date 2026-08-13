import sqlite3
import json
from datetime import datetime

DB_NAME = "governance.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS use_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            industry TEXT NOT NULL,
            risk_score REAL NOT NULL,
            risk_level TEXT NOT NULL,
            privacy_score REAL,
            bias_score REAL,
            oversight_score REAL,
            explainability_score REAL,
            security_score REAL,
            decision_impact_score REAL,
            regulatory_exposure_score REAL,
            model_risk_score REAL,
            monitoring_score REAL,
            data_score REAL,
            jurisdiction TEXT,
            assessment_method TEXT,
            rule_version TEXT,
            citations TEXT,
            timestamp TEXT NOT NULL
        )
    ''')
    # Safe migration for databases created by the original prototype.
    existing = {row[1] for row in cursor.execute("PRAGMA table_info(use_cases)")}
    for name, declaration in {
        "decision_impact_score": "REAL", "regulatory_exposure_score": "REAL",
        "model_risk_score": "REAL", "monitoring_score": "REAL", "data_score": "REAL",
        "jurisdiction": "TEXT", "assessment_method": "TEXT", "rule_version": "TEXT",
    }.items():
        if name not in existing:
            cursor.execute(f"ALTER TABLE use_cases ADD COLUMN {name} {declaration}")
    conn.commit()
    conn.close()

def save_assessment(title, description, industry, result):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO use_cases (
            title, description, industry, risk_score, risk_level,
            privacy_score, bias_score, oversight_score, explainability_score, security_score,
            decision_impact_score, regulatory_exposure_score, model_risk_score, monitoring_score, data_score,
            jurisdiction, assessment_method, rule_version, citations, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        title, description, industry,
        result["overall_risk_score"], result["risk_level"],
        result["scores"]["privacy"], result["scores"]["bias_fairness"],
        result["scores"]["human_oversight"], result["scores"]["explainability"],
        result["scores"]["security"],
        result["scores"]["decision_impact"], result["scores"]["regulatory_exposure"],
        result["scores"]["model_risk"], result["scores"]["monitoring"], result["scores"]["data"],
        result.get("jurisdiction", "Not specified"), result.get("assessment_method"), result.get("rule_version"),
        json.dumps(result["citations"]),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()

def get_all_assessments():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM use_cases ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        item = dict(row)
        try:
            item["citations"] = json.loads(item["citations"])
        except Exception:
            item["citations"] = []
        results.append(item)
    return results
