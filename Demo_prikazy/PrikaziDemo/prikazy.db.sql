BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "groups" (
	"id_groups"	INTEGER NOT NULL,
	"name_groups"	varchar(255) NOT NULL,
	"curator_id"	INTEGER,
	PRIMARY KEY("id_groups" AUTOINCREMENT),
	FOREIGN KEY("curator_id") REFERENCES "users"("id_users")
);
CREATE TABLE IF NOT EXISTS "order_statuses" (
	"id_order_statuses"	INTEGER NOT NULL,
	"name_order_statuses"	varchar(255) NOT NULL,
	PRIMARY KEY("id_order_statuses" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "order_students" (
	"id_order_students"	INTEGER NOT NULL,
	"order_id"	INTEGER NOT NULL,
	"student_id"	INTEGER NOT NULL,
	"reason"	varchar(255) NOT NULL,
	"status"	varchar(255) NOT NULL DEFAULT 'Активен',
	"comment"	varchar(255),
	PRIMARY KEY("id_order_students" AUTOINCREMENT),
	FOREIGN KEY("order_id") REFERENCES "orders"("id_orders"),
	FOREIGN KEY("student_id") REFERENCES "students"("id_students")
);
CREATE TABLE IF NOT EXISTS "order_types" (
	"id_order_types"	INTEGER NOT NULL,
	"name_order_types"	varchar(255) NOT NULL,
	PRIMARY KEY("id_order_types" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "orders" (
	"id_orders"	INTEGER NOT NULL,
	"order_number"	varchar(255) NOT NULL UNIQUE,
	"order_date"	date NOT NULL,
	"order_type_id"	INTEGER NOT NULL,
	"status_order_id"	INTEGER NOT NULL,
	"responsible_user_id"	INTEGER NOT NULL,
	"order_text"	varchar(255) NOT NULL,
	PRIMARY KEY("id_orders" AUTOINCREMENT),
	FOREIGN KEY("order_type_id") REFERENCES "order_types"("id_order_types"),
	FOREIGN KEY("status_order_id") REFERENCES "order_statuses"("id_order_statuses"),
	FOREIGN KEY("responsible_user_id") REFERENCES "users"("id_users")
);
CREATE TABLE IF NOT EXISTS "roles" (
	"id_roles"	INTEGER NOT NULL,
	"name_roles"	varchar(255) NOT NULL,
	PRIMARY KEY("id_roles" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "students" (
	"id_students"	INTEGER NOT NULL,
	"FIO"	varchar(255) NOT NULL,
	"group_id"	INTEGER NOT NULL,
	PRIMARY KEY("id_students" AUTOINCREMENT),
	FOREIGN KEY("group_id") REFERENCES "groups"("id_groups")
);
CREATE TABLE IF NOT EXISTS "users" (
	"id_users"	INTEGER NOT NULL,
	"role_id"	INTEGER NOT NULL,
	"FIO"	varchar(255) NOT NULL,
	"login"	varchar(255) NOT NULL,
	"pass"	varchar(255) NOT NULL,
	PRIMARY KEY("id_users" AUTOINCREMENT),
	FOREIGN KEY("role_id") REFERENCES "roles"("id_roles")
);
INSERT INTO "groups" VALUES (1,'ИСП-23',3);
INSERT INTO "groups" VALUES (2,'ИСП-24',4);
INSERT INTO "groups" VALUES (3,'КОД-23',3);
INSERT INTO "groups" VALUES (4,'ТЕСТ-23',6);
INSERT INTO "order_statuses" VALUES (1,'Черновик');
INSERT INTO "order_statuses" VALUES (2,'Подписан');
INSERT INTO "order_statuses" VALUES (3,'Отменён');
INSERT INTO "order_statuses" VALUES (4,'Архивный');
INSERT INTO "order_students" VALUES (1,1,1,'Зачисление по результатам экзаменов','Активен','');
INSERT INTO "order_students" VALUES (2,1,2,'Зачисление по результатам экзаменов','Активен','');
INSERT INTO "order_students" VALUES (4,3,4,'Перевод на 2 курс','Активен','');
INSERT INTO "order_students" VALUES (5,4,5,'Академический отпуск по болезни','Активен','');
INSERT INTO "order_students" VALUES (6,5,6,'Восстановление после отчисления','Активен','');
INSERT INTO "order_students" VALUES (7,7,7,'Зачисление по результатам экзаменов','Активен','Тестовая запись');
INSERT INTO "order_students" VALUES (8,8,1,'Неуспеваемость','Активен','Не для куратора ТЕСТ-23');
INSERT INTO "order_students" VALUES (9,1,3,'121','Активен','1s');
INSERT INTO "order_students" VALUES (11,1,8,'f','Отменён','vc');
INSERT INTO "order_types" VALUES (1,'Зачисление');
INSERT INTO "order_types" VALUES (2,'Отчисление');
INSERT INTO "order_types" VALUES (3,'Перевод');
INSERT INTO "order_types" VALUES (4,'Академический отпуск');
INSERT INTO "order_types" VALUES (5,'Восстановление');
INSERT INTO "orders" VALUES (1,'П-123/25','2025-02-27',1,2,1,'О зачислении студентов на 1 курс');
INSERT INTO "orders" VALUES (3,'П-125/25','2025-03-15',3,1,1,'О переводе на следующий курс');
INSERT INTO "orders" VALUES (4,'П-126/25','2025-03-20',4,4,2,'О предоставлении академического отпуска');
INSERT INTO "orders" VALUES (5,'П-127/25','2025-04-01',1,2,1,'О зачислении в порядке перевода');
INSERT INTO "orders" VALUES (6,'П-128/25','2025-04-05',5,1,2,'О восстановлении студентов');
INSERT INTO "orders" VALUES (7,'П-ТЕСТ-01','2025-04-01',1,1,7,'Тестовый приказ: зачисление студентов группы ТЕСТ-23');
INSERT INTO "orders" VALUES (8,'П-ТЕСТ-02','2025-04-02',2,2,7,'Тестовый приказ: отчисление студентов другой группы');
INSERT INTO "orders" VALUES (9,'121','1009-02-11',1,3,5,'12');
INSERT INTO "roles" VALUES (1,'Администратор');
INSERT INTO "roles" VALUES (2,'Куратор');
INSERT INTO "roles" VALUES (3,'Гость');
INSERT INTO "students" VALUES (1,'Михайлюк Анна Вячеславовна',1);
INSERT INTO "students" VALUES (2,'Ситдикова Елена Анатольевна',1);
INSERT INTO "students" VALUES (3,'Ворсин Пётр Евгеньевич',2);
INSERT INTO "students" VALUES (4,'Старикова Елена Павловна',2);
INSERT INTO "students" VALUES (5,'Никифорова Весения Николаевна',3);
INSERT INTO "students" VALUES (6,'Сазонов Руслан Германович',3);
INSERT INTO "students" VALUES (7,'Студент Первый Тестовый',4);
INSERT INTO "students" VALUES (8,'Студент Второй Тестовый',4);
INSERT INTO "users" VALUES (1,1,'Иванов Иван Иванович','admin','admin123');
INSERT INTO "users" VALUES (2,1,'Петрова Анна Сергеевна','admin2','admin123');
INSERT INTO "users" VALUES (3,2,'Сидоров Пётр Алексеевич','curator1','cur123');
INSERT INTO "users" VALUES (4,2,'Кузнецова Мария Олеговна','curator2','cur123');
INSERT INTO "users" VALUES (5,3,'Гостевой Пользователь','guest','guest');
INSERT INTO "users" VALUES (6,2,'Тестовый Куратор','111','111');
INSERT INTO "users" VALUES (7,1,'Тестовый Администратор','222','222');
COMMIT;
