USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

INSERT INTO SUPPLIERS VALUES
('S001','SterilePack Materials','US',0.018,94),
('S002','MediFilm Components','EU',0.072,74),
('S003','Prime Reagent Supply','US',0.041,86),
('S004','Global Polymer Health','APAC',0.083,71);

INSERT INTO MATERIAL_LOTS VALUES
('ML1001','S001','sterile_barrier','2026-03-20',0),
('ML1002','S002','pouch_film','2026-03-22',4),
('ML1003','S003','reagent','2026-03-25',1),
('ML1004','S004','polymer_component','2026-03-26',5);

INSERT INTO PRODUCT_LOTS VALUES
('L1001','sterile_infusion_kit','ML1001','2026-04-01','2026-04-08',24000,23000,3),
('L1002','surgical_tray','ML1002','2026-04-05','2026-04-12',48000,46500,8),
('L1003','diagnostic_cartridge','ML1003','2026-04-09','2026-04-16',36000,35000,4),
('L1004','collection_tube','ML1004','2026-04-11','2026-04-18',52000,50500,9);

INSERT INTO PRODUCTION_RUNS VALUES
('RUN1001','L1001','LINE_A','day',12,1,23000),
('RUN1002','L1002','LINE_C','night',155,4,46500),
('RUN1003','L1003','LINE_B','swing',36,1,35000),
('RUN1004','L1004','LINE_D','night',184,5,50500);

INSERT INTO QUALITY_TESTS VALUES
('QT1001','L1001',0.31,18,32.4,2.1,0,0),
('QT1002','L1002',0.04,128,25.8,12.9,6,5),
('QT1003','L1003',0.18,45,30.2,4.7,1,1),
('QT1004','L1004',0.03,146,24.9,13.7,8,7);

INSERT INTO ENVIRONMENTAL_LOGS VALUES
('ENV1001','L1001',4,0,24.2),
('ENV1002','L1002',96,74,28.7),
('ENV1003','L1003',18,8,25.1),
('ENV1004','L1004',160,120,30.1);

INSERT INTO DISTRIBUTION_EXPOSURE VALUES
('D1001','L1001',23000,3,31),
('D1002','L1002',46500,8,27),
('D1003','L1003',35000,4,23),
('D1004','L1004',50500,9,21);

INSERT INTO COMPLAINTS VALUES
('CMP1001','L1002','2026-04-28','high','Customer reported sterile barrier leakage and weak side seal after shipment.'),
('CMP1002','L1002','2026-04-29','critical','Complaint includes patient safety language and repeated field failure concern.'),
('CMP1003','L1003','2026-04-27','medium','Customer noted minor label mismatch with no patient safety language.'),
('CMP1004','L1004','2026-04-30','critical','Field report mentions sterility concern, leakage, and possible contamination.'),
('CMP1005','L1004','2026-05-01','high','Repeated complaint cluster for seal leak and particulate contamination.');

INSERT INTO DEVIATION_REPORTS VALUES
('DEV1001','L1002','2026-04-06','Deviation records storage temperature excursion outside validated range before release.'),
('DEV1002','L1002','2026-04-07','Deviation notes repeated sterile barrier leakage and seal pressure drift.'),
('DEV1003','L1004','2026-04-12','Deviation links defect pattern to supplier nonconformance and material lot variability.');

INSERT INTO CAPA_RECORDS VALUES
('CAPA1001','L1002','2026-04-30','open','CAPA opened for packaging seal failure and field failure complaints.'),
('CAPA1002','L1004','2026-05-01','investigating','CAPA opened for supplier quality issue, contamination concern, and patient safety language.');

INSERT INTO QUALITY_EVENTS VALUES
('L1001','LOW_RECALL_RISK',FALSE,'none'),
('L1002','RECALL_RISK',TRUE,'field_correction'),
('L1003','WATCHLIST',FALSE,'expanded_sampling'),
('L1004','RECALL_RISK',TRUE,'forced_quarantine');
