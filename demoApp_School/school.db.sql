BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "equipment_types" (
	"id_equipment_types"	INTEGER NOT NULL,
	"name_equipment_types"	TEXT NOT NULL,
	PRIMARY KEY("id_equipment_types" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "locations" (
	"id_locations"	INTEGER NOT NULL,
	"name_locations"	TEXT NOT NULL,
	PRIMARY KEY("id_locations" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "request_statuses" (
	"id_request_statuses"	INTEGER,
	"name_request_statuses"	TEXT NOT NULL,
	PRIMARY KEY("id_request_statuses")
);
CREATE TABLE IF NOT EXISTS "requests" (
	"id_requests"	INTEGER,
	"equipment_type_id"	INTEGER NOT NULL,
	"location_id"	INTEGER NOT NULL,
	"description"	TEXT NOT NULL,
	"photo"	TEXT,
	"author_user_id"	INTEGER NOT NULL,
	"creation_date"	TEXT NOT NULL,
	"completion_date"	TEXT,
	"status_id"	INTEGER NOT NULL DEFAULT 1,
	"request_number"	INTEGER NOT NULL,
	"taken_by_user_id"	INTEGER,
	"completed_by_user_id"	INTEGER,
	FOREIGN KEY("equipment_type_id") REFERENCES "equipment_types"("id_equipment_types"),
	FOREIGN KEY("location_id") REFERENCES "locations"("id_locations"),
	FOREIGN KEY("author_user_id") REFERENCES "users"("id_users"),
	FOREIGN KEY("status_id") REFERENCES "request_statuses"("id_request_statuses"),
	FOREIGN KEY("taken_by_user_id") REFERENCES "users"("id_users"),
	FOREIGN KEY("completed_by_user_id") REFERENCES "users"("id_users"),
	PRIMARY KEY("id_requests")
);
CREATE TABLE IF NOT EXISTS "roles" (
	"id_roles"	INTEGER,
	"name_roles"	TEXT NOT NULL,
	PRIMARY KEY("id_roles")
);
CREATE TABLE IF NOT EXISTS "users" (
	"id_users"	INTEGER,
	"full_name"	TEXT NOT NULL,
	"login"	TEXT NOT NULL UNIQUE,
	"pass"	TEXT NOT NULL,
	"role_id"	INTEGER NOT NULL,
	FOREIGN KEY("role_id") REFERENCES "roles"("id_roles"),
	PRIMARY KEY("id_users")
);
INSERT INTO "equipment_types" VALUES (1,'Ноутбук');
INSERT INTO "equipment_types" VALUES (2,'Персональный компьютер');
INSERT INTO "equipment_types" VALUES (3,'Проектор');
INSERT INTO "equipment_types" VALUES (4,'Принтер');
INSERT INTO "equipment_types" VALUES (5,'Интерактивная доска');
INSERT INTO "equipment_types" VALUES (6,'МФУ');
INSERT INTO "locations" VALUES (1,'Кабинет 101');
INSERT INTO "locations" VALUES (2,'Кабинет 204');
INSERT INTO "locations" VALUES (3,'Кабинет 305');
INSERT INTO "locations" VALUES (4,'Библиотека');
INSERT INTO "locations" VALUES (5,'Серверная');
INSERT INTO "locations" VALUES (6,'Актовый зал');
INSERT INTO "locations" VALUES (7,'Кабинет информатики');
INSERT INTO "request_statuses" VALUES (1,'Не в работе');
INSERT INTO "request_statuses" VALUES (2,'В работе');
INSERT INTO "request_statuses" VALUES (3,'Готово');
INSERT INTO "request_statuses" VALUES (4,'Списано');
INSERT INTO "requests" VALUES (1,4,2,'Принтер не печатает, мигает индикатор ошибки',NULL,3,'2025-12-01',NULL,1,1001,NULL,NULL);
INSERT INTO "requests" VALUES (3,1,7,'Ноутбук не включается, не реагирует на кнопку питания',NULL,3,'2025-11-28','2026-12-20',2,1003,1,2);
INSERT INTO "requests" VALUES (4,2,1,'ПК зависает при загрузке, синий экран',NULL,5,'2025-11-29','2026-12-20',3,1004,6,2);
INSERT INTO "requests" VALUES (6,2,1,'Системный блок не ремонтируется, устарел',NULL,4,'2025-11-10','2025-11-12',3,1006,6,6);
INSERT INTO "requests" VALUES (7,2,5,'не робит',NULL,3,'2026-12-20',NULL,1,1007,NULL,NULL);
INSERT INTO "roles" VALUES (1,'Администратор');
INSERT INTO "roles" VALUES (2,'Техник');
INSERT INTO "roles" VALUES (3,'Учитель');
INSERT INTO "roles" VALUES (4,'Удалённый пользователь');
INSERT INTO "users" VALUES (1,'Администратор Системы','admin','admin',1);
INSERT INTO "users" VALUES (2,'Иванов Иван Иванович','tech','tech',2);
INSERT INTO "users" VALUES (3,'Петрова Анна Сергеевна','teacher','teacher',3);
INSERT INTO "users" VALUES (4,'Сидоров Пётр Алексеевич','sidorov','12345',3);
INSERT INTO "users" VALUES (5,'Кузнецова Мария Викторовна','kuznetsova','12345',3);
INSERT INTO "users" VALUES (6,'Смирнов Алексей Олегович','smirnov','tech2',2);
COMMIT;
