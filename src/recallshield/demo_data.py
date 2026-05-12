from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
import random

import pandas as pd


@dataclass(frozen=True)
class DemoDataset:
    suppliers: pd.DataFrame
    material_lots: pd.DataFrame
    product_lots: pd.DataFrame
    production_runs: pd.DataFrame
    quality_tests: pd.DataFrame
    environmental_logs: pd.DataFrame
    distribution: pd.DataFrame
    complaints: pd.DataFrame
    deviations: pd.DataFrame
    capa_records: pd.DataFrame
    quality_events: pd.DataFrame


PRODUCTS = ["sterile_infusion_kit", "diagnostic_cartridge", "surgical_tray", "collection_tube"]
DEFECT_THEMES = ["seal leak", "sterility concern", "particulate", "label mismatch", "supplier defect", "temperature excursion"]


def build_demo_dataset(seed: int = 31, lot_count: int = 260) -> DemoDataset:
    rng = random.Random(seed)
    base = date(2026, 5, 1)

    suppliers = pd.DataFrame(
        [
            {
                "supplier_id": f"S{i:03d}",
                "supplier_name": f"Supplier {i:03d}",
                "region": rng.choice(["US", "EU", "APAC", "LATAM"]),
                "supplier_defect_rate_180d": round(rng.uniform(0.005, 0.09), 4),
                "supplier_audit_score": rng.randint(68, 99),
            }
            for i in range(1, 18)
        ]
    )

    material_lots = []
    product_lots = []
    production_runs = []
    quality_tests = []
    environmental_logs = []
    distribution = []
    complaints = []
    deviations = []
    capa_records = []
    quality_events = []

    for lot_idx in range(1, lot_count + 1):
        lot_id = f"L{lot_idx:05d}"
        supplier = suppliers.sample(1, random_state=seed + lot_idx).iloc[0]
        product_family = rng.choice(PRODUCTS)
        produced_on = base - timedelta(days=rng.randint(1, 220))
        latent_risk = rng.random()
        supplier_risky = supplier["supplier_defect_rate_180d"] > 0.055 or supplier["supplier_audit_score"] < 78
        process_risky = latent_risk > 0.72

        material_lot_id = f"ML{lot_idx:05d}"
        material_prior_nc = rng.randint(1, 5) if supplier_risky and rng.random() < 0.65 else rng.randint(0, 1)
        material_lots.append(
            {
                "material_lot_id": material_lot_id,
                "supplier_id": supplier["supplier_id"],
                "material_type": rng.choice(["pouch_film", "sterile_barrier", "reagent", "polymer_component"]),
                "received_date": produced_on - timedelta(days=rng.randint(3, 35)),
                "material_lot_prior_nc_count": material_prior_nc,
            }
        )

        units_shipped = rng.randint(1500, 55000)
        regions = rng.randint(1, 9)
        product_lots.append(
            {
                "lot_id": lot_id,
                "product_family": product_family,
                "material_lot_id": material_lot_id,
                "produced_on": produced_on,
                "release_date": produced_on + timedelta(days=rng.randint(3, 12)),
                "units_produced": units_shipped + rng.randint(100, 1800),
                "units_shipped": units_shipped,
                "distribution_region_count": regions,
            }
        )

        line_downtime = rng.randint(40, 190) if process_risky else rng.randint(0, 45)
        changeovers = rng.randint(2, 5) if process_risky else rng.randint(0, 2)
        production_runs.append(
            {
                "run_id": f"RUN{lot_idx:05d}",
                "lot_id": lot_id,
                "line_id": rng.choice(["LINE_A", "LINE_B", "LINE_C", "LINE_D"]),
                "operator_shift": rng.choice(["day", "swing", "night"]),
                "line_downtime_minutes": line_downtime,
                "line_changeover_count": changeovers,
                "batch_size": units_shipped,
            }
        )

        seal_stddev = round(rng.uniform(6.5, 14.0), 2) if process_risky else round(rng.uniform(1.1, 5.2), 2)
        sterility_margin = round(rng.uniform(0.01, 0.08), 3) if process_risky else round(rng.uniform(0.12, 0.44), 3)
        leak_failures = rng.randint(2, 9) if process_risky else rng.randint(0, 1)
        quality_tests.append(
            {
                "test_id": f"QT{lot_idx:05d}",
                "lot_id": lot_id,
                "sterility_test_margin": sterility_margin,
                "bioburden_count": rng.randint(40, 160) if process_risky else rng.randint(0, 55),
                "package_seal_strength_avg": round(rng.uniform(22, 38), 2),
                "seal_strength_stddev": seal_stddev,
                "package_leak_test_failures": leak_failures,
                "inspection_failure_count": rng.randint(2, 8) if process_risky else rng.randint(0, 1),
            }
        )

        temp_excursion = rng.randint(45, 220) if process_risky or supplier_risky else rng.randint(0, 25)
        humidity_excursion = rng.randint(30, 160) if process_risky else rng.randint(0, 20)
        environmental_logs.append(
            {
                "environment_log_id": f"ENV{lot_idx:05d}",
                "lot_id": lot_id,
                "temperature_excursion_minutes": temp_excursion,
                "humidity_excursion_minutes": humidity_excursion,
                "max_temperature_c": round(24 + temp_excursion / 75 + rng.uniform(0, 3), 1),
            }
        )

        distribution.append(
            {
                "distribution_id": f"D{lot_idx:05d}",
                "lot_id": lot_id,
                "units_shipped": units_shipped,
                "distribution_region_count": regions,
                "days_since_release": max(1, (base - produced_on).days),
            }
        )

        complaint_count = rng.randint(4, 14) if process_risky else rng.randint(0, 3)
        deviation_count = rng.randint(2, 7) if process_risky else rng.randint(0, 1)
        capa_count = rng.randint(1, 4) if process_risky or supplier_risky else 0

        for c in range(complaint_count):
            theme = rng.choice(DEFECT_THEMES if process_risky else ["label mismatch", "minor packaging concern", "cosmetic issue"])
            complaints.append(
                {
                    "complaint_id": f"CMP{lot_idx:05d}_{c}",
                    "lot_id": lot_id,
                    "complaint_date": produced_on + timedelta(days=rng.randint(20, 100)),
                    "severity": rng.choice(["medium", "high", "critical"]) if process_risky else rng.choice(["low", "medium"]),
                    "complaint_text": _quality_text("complaint", theme, process_risky),
                }
            )

        for d in range(deviation_count):
            theme = rng.choice(DEFECT_THEMES)
            deviations.append(
                {
                    "deviation_id": f"DEV{lot_idx:05d}_{d}",
                    "lot_id": lot_id,
                    "opened_date": produced_on + timedelta(days=rng.randint(0, 12)),
                    "deviation_text": _quality_text("deviation", theme, process_risky),
                }
            )

        for cap in range(capa_count):
            theme = rng.choice(DEFECT_THEMES)
            capa_records.append(
                {
                    "capa_id": f"CAPA{lot_idx:05d}_{cap}",
                    "lot_id": lot_id,
                    "opened_date": produced_on + timedelta(days=rng.randint(5, 80)),
                    "status": rng.choice(["open", "investigating", "closed"]),
                    "capa_text": _quality_text("capa", theme, process_risky or supplier_risky),
                }
            )

        risk_points = (
            (28 if supplier_risky else 0)
            + material_prior_nc * 7
            + (25 if process_risky else 0)
            + int(temp_excursion / 12)
            + leak_failures * 6
            + deviation_count * 5
            + complaint_count * 4
            + capa_count * 8
            + (10 if regions >= 7 else 0)
        )
        if risk_points >= 85:
            label = "RECALL_RISK"
            event_type = rng.choice(["recall", "field_correction", "forced_quarantine", "serious_complaint_cluster"])
        elif risk_points >= 52:
            label = "WATCHLIST"
            event_type = rng.choice(["nonconformance_cluster", "expanded_sampling", "supplier_investigation"])
        else:
            label = "LOW_RECALL_RISK"
            event_type = "none"
        quality_events.append(
            {
                "lot_id": lot_id,
                "recall_risk_label": label,
                "serious_quality_event_90d": label == "RECALL_RISK",
                "event_type": event_type,
            }
        )

    return DemoDataset(
        suppliers=suppliers,
        material_lots=pd.DataFrame(material_lots),
        product_lots=pd.DataFrame(product_lots),
        production_runs=pd.DataFrame(production_runs),
        quality_tests=pd.DataFrame(quality_tests),
        environmental_logs=pd.DataFrame(environmental_logs),
        distribution=pd.DataFrame(distribution),
        complaints=pd.DataFrame(complaints),
        deviations=pd.DataFrame(deviations),
        capa_records=pd.DataFrame(capa_records),
        quality_events=pd.DataFrame(quality_events),
    )


def as_tables(dataset: DemoDataset | None = None) -> dict[str, pd.DataFrame]:
    dataset = dataset or build_demo_dataset()
    return {
        "suppliers": dataset.suppliers,
        "material_lots": dataset.material_lots,
        "product_lots": dataset.product_lots,
        "production_runs": dataset.production_runs,
        "quality_tests": dataset.quality_tests,
        "environmental_logs": dataset.environmental_logs,
        "distribution": dataset.distribution,
        "complaints": dataset.complaints,
        "deviations": dataset.deviations,
        "capa_records": dataset.capa_records,
        "quality_events": dataset.quality_events,
    }


def _quality_text(kind: str, theme: str, high_risk: bool) -> str:
    if theme == "seal leak":
        return f"{kind} notes repeated sterile barrier leakage and weak side seal integrity after shipment."
    if theme == "sterility concern":
        return f"{kind} documents possible sterility assurance concern with elevated bioburden language."
    if theme == "particulate":
        return f"{kind} mentions visible particulate and product contamination concern during inspection."
    if theme == "supplier defect":
        return f"{kind} links defect pattern to supplier nonconformance and material lot variability."
    if theme == "temperature excursion":
        return f"{kind} records storage temperature excursion outside validated range before release."
    if high_risk:
        return f"{kind} contains patient safety language and repeated field failure concern."
    return f"{kind} describes minor quality issue with no patient safety language."
