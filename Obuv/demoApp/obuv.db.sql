BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "categories" (
	"id_categories"	INTEGER NOT NULL,
	"name_categories"	varchar(255) NOT NULL,
	PRIMARY KEY("id_categories" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "goods" (
	"id_goods"	INTEGER NOT NULL,
	"article"	varchar(255) NOT NULL,
	"good_name"	varchar(255) NOT NULL,
	"unit_id"	INTEGER NOT NULL,
	"price"	decimal NOT NULL,
	"supplier_id"	INTEGER NOT NULL,
	"manufacturer_id"	INTEGER NOT NULL,
	"good_category_id"	INTEGER NOT NULL,
	"current_discount"	INTEGER NOT NULL,
	"in_stock"	INTEGER NOT NULL,
	"good_description"	varchar(255) NOT NULL,
	"photo"	varchar(255),
	PRIMARY KEY("id_goods" AUTOINCREMENT),
	FOREIGN KEY("unit_id") REFERENCES "units"("id_units"),
	FOREIGN KEY("supplier_id") REFERENCES "suppliers"("id_suppliers"),
	FOREIGN KEY("manufacturer_id") REFERENCES "manufacturers"("id_manufacturers"),
	FOREIGN KEY("good_category_id") REFERENCES "categories"("id_categories")
);
CREATE TABLE IF NOT EXISTS "manufacturers" (
	"id_manufacturers"	INTEGER NOT NULL,
	"name_manufacturers"	varchar(255) NOT NULL,
	PRIMARY KEY("id_manufacturers" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "order_statuses" (
	"id_order_statuses"	INTEGER NOT NULL,
	"name_order_statuses"	varchar(255) NOT NULL,
	PRIMARY KEY("id_order_statuses" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "orders" (
	"id_orders"	INTEGER NOT NULL,
	"article"	varchar(255) NOT NULL,
	"order_creation_date"	date NOT NULL,
	"delivery_date"	date NOT NULL,
	"pickup_point_address_id"	INTEGER NOT NULL,
	"auth_user_FIO_id"	INTEGER NOT NULL,
	"getting_code"	INTEGER NOT NULL,
	"status_order_id"	INTEGER NOT NULL,
	PRIMARY KEY("id_orders" AUTOINCREMENT),
	FOREIGN KEY("pickup_point_address_id") REFERENCES "pickup_points"("id_pickup_points"),
	FOREIGN KEY("auth_user_FIO_id") REFERENCES "users"("id_users"),
	FOREIGN KEY("status_order_id") REFERENCES "order_statuses"("id_order_statuses")
);
CREATE TABLE IF NOT EXISTS "pickup_points" (
	"id_pickup_points"	INTEGER NOT NULL,
	"pickup_point_address"	varchar(255) NOT NULL,
	PRIMARY KEY("id_pickup_points" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "roles" (
	"id_roles"	INTEGER NOT NULL,
	"name_roles"	varchar(255) NOT NULL,
	PRIMARY KEY("id_roles" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "suppliers" (
	"id_suppliers"	INTEGER NOT NULL,
	"name_suppliers"	varchar(255) NOT NULL,
	PRIMARY KEY("id_suppliers" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "units" (
	"id_units"	INTEGER NOT NULL,
	"name_units"	varchar(255) NOT NULL,
	PRIMARY KEY("id_units" AUTOINCREMENT)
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
INSERT INTO "categories" VALUES (1,'Женская обувь');
INSERT INTO "categories" VALUES (2,'Мужская обувь');
INSERT INTO "goods" VALUES (1,'А112Т4','Ботинки',1,4990,1,1,1,3,6,'Женские Ботинки демисезонные kari','1.jpg');
INSERT INTO "goods" VALUES (2,'F635R4','Ботинки',1,3244,2,2,1,2,13,'Ботинки Marco Tozzi женские демисезонные, размер 39, цвет бежевый','2.jpg');
INSERT INTO "goods" VALUES (3,'H782T5','Туфли',1,4499,1,1,2,4,5,'Туфли kari мужские классика MYZ21AW-450A, размер 43, цвет: черный','3.jpg');
INSERT INTO "goods" VALUES (4,'G783F5','Ботинки',1,5900,1,3,2,2,8,'Мужские ботинки Рос-Обувь кожаные с натуральным мехом','4.jpg');
INSERT INTO "goods" VALUES (5,'J384T6','Ботинки',1,3800,2,4,2,2,16,'B3430/14 Полуботинки мужские Rieker','5.jpg');
INSERT INTO "goods" VALUES (6,'D572U8','Кроссовки',1,4100,2,3,2,3,6,'129615-4 Кроссовки мужские','6.jpg');
INSERT INTO "goods" VALUES (7,'F572H7','Туфли',1,2700,1,2,1,2,14,'Туфли Marco Tozzi женские летние, размер 39, цвет черный','7.jpg');
INSERT INTO "goods" VALUES (8,'D329H3','Полуботинки',1,1890,2,5,1,4,4,'Полуботинки Alessio Nesca женские 3-30797-47, размер 37, цвет: бордовый','8.jpg');
INSERT INTO "goods" VALUES (9,'B320R5','Туфли',1,4300,1,4,1,2,6,'Туфли Rieker женские демисезонные, размер 41, цвет коричневый','9.jpg');
INSERT INTO "goods" VALUES (10,'G432E4','Туфли',1,2800,1,1,1,3,15,'Туфли kari женские TR-YR-413017, размер 37, цвет: черный','10.jpg');
INSERT INTO "goods" VALUES (11,'S213E3','Полуботинки',1,2156,2,6,2,3,6,'407700/01-01 Полуботинки мужские CROSBY',NULL);
INSERT INTO "goods" VALUES (12,'E482R4','Полуботинки',1,1800,1,1,1,2,14,'Полуботинки kari женские MYZ20S-149, размер 41, цвет: черный',NULL);
INSERT INTO "goods" VALUES (13,'S634B5','Кеды',1,5500,2,6,2,3,0,'Кеды Caprice мужские демисезонные, размер 42, цвет черный',NULL);
INSERT INTO "goods" VALUES (14,'K345R4','Полуботинки',1,2100,2,6,2,2,3,'407700/01-02 Полуботинки мужские CROSBY',NULL);
INSERT INTO "goods" VALUES (15,'O754F4','Туфли',1,5400,2,4,1,4,18,'Туфли женские демисезонные Rieker артикул 55073-68/37',NULL);
INSERT INTO "goods" VALUES (16,'G531F4','Ботинки',1,6600,1,1,1,12,9,'Ботинки женские зимние ROMER арт. 893167-01 Черный',NULL);
INSERT INTO "goods" VALUES (17,'J542F5','Тапочки',1,500,1,1,2,13,0,'Тапочки мужские Арт.70701-55-67син р.41',NULL);
INSERT INTO "goods" VALUES (18,'B431R5','Ботинки',1,2700,2,4,2,2,5,'Мужские кожаные ботинки/мужские ботинки',NULL);
INSERT INTO "goods" VALUES (19,'P764G4','Туфли',1,6800,1,6,1,15,15,'Туфли женские, ARGO, размер 38',NULL);
INSERT INTO "goods" VALUES (20,'C436G5','Ботинки',1,10200,1,5,1,15,9,'Ботинки женские, ARGO, размер 40',NULL);
INSERT INTO "goods" VALUES (21,'F427R5','Ботинки',1,11800,2,4,1,15,11,'Ботинки на молнии с декоративной пряжкой FRAU',NULL);
INSERT INTO "goods" VALUES (22,'N457T5','Полуботинки',1,4600,1,6,1,3,13,'Полуботинки Ботинки черные зимние, мех',NULL);
INSERT INTO "goods" VALUES (23,'D364R4','Туфли',1,12400,1,1,1,16,5,'Туфли Luiza Belly женские Kate-lazo черные из натуральной замши',NULL);
INSERT INTO "goods" VALUES (24,'S326R5','Тапочки',1,9900,2,6,2,17,15,'Мужские кожаные тапочки "Профиль С.Дали" ',NULL);
INSERT INTO "goods" VALUES (25,'L754R4','Полуботинки',1,1700,1,1,1,2,7,'Полуботинки kari женские WB2020SS-26, размер 38, цвет: черный',NULL);
INSERT INTO "goods" VALUES (26,'M542T5','Кроссовки',1,2800,2,4,2,18,3,'Кроссовки мужские TOFA',NULL);
INSERT INTO "goods" VALUES (27,'D268G5','Туфли',1,4399,2,4,1,3,12,'Туфли Rieker женские демисезонные, размер 36, цвет коричневый',NULL);
INSERT INTO "goods" VALUES (28,'T324F5','Сапоги',1,4699,1,6,1,2,5,'Сапоги замша Цвет: синий',NULL);
INSERT INTO "goods" VALUES (29,'K358H6','Тапочки',1,599,1,4,2,20,2,'Тапочки мужские син р.41',NULL);
INSERT INTO "goods" VALUES (30,'H535R5','Ботинки',1,2300,2,4,1,2,7,'Женские Ботинки демисезонные',NULL);
INSERT INTO "manufacturers" VALUES (1,'Kari');
INSERT INTO "manufacturers" VALUES (2,'Marco Tozzi');
INSERT INTO "manufacturers" VALUES (3,'Рос');
INSERT INTO "manufacturers" VALUES (4,'Rieker');
INSERT INTO "manufacturers" VALUES (5,'Alessio Nesca');
INSERT INTO "manufacturers" VALUES (6,'CROSBY');
INSERT INTO "order_statuses" VALUES (1,'Завершен');
INSERT INTO "order_statuses" VALUES (2,'Новый');
INSERT INTO "orders" VALUES (1,'А112Т4, 2, F635R4, 2','2025-02-27','2025-04-20',1,4,901,1);
INSERT INTO "orders" VALUES (2,'H782T5, 1, G783F5, 1','2022-09-28','2025-04-21',11,1,902,1);
INSERT INTO "orders" VALUES (3,'J384T6, 10, D572U8, 10','2025-03-21','2025-04-22',2,2,903,1);
INSERT INTO "orders" VALUES (4,'F572H7, 5, D329H3, 4','2025-02-20','2025-04-23',11,3,904,1);
INSERT INTO "orders" VALUES (5,'А112Т4, 2, F635R4, 2','2025-03-17','2025-04-24',2,4,905,1);
INSERT INTO "orders" VALUES (6,'H782T5, 1, G783F5, 1','2025-03-01','2025-04-25',15,1,906,1);
INSERT INTO "orders" VALUES (7,'J384T6, 10, D572U8, 10','2025-02-30','2025-04-26',3,2,907,1);
INSERT INTO "orders" VALUES (8,'F572H7, 5, D329H3, 4','2025-03-31','2025-04-27',19,3,908,2);
INSERT INTO "orders" VALUES (9,'B320R5, 5, G432E4, 1','2025-04-02','2025-04-28',5,4,909,2);
INSERT INTO "orders" VALUES (10,'S213E3, 5, E482R4, 5','2025-04-03','2025-04-29',19,4,910,2);
INSERT INTO "pickup_points" VALUES (1,'420151, г. Лесной, ул. Вишневая, 32');
INSERT INTO "pickup_points" VALUES (2,'125061, г. Лесной, ул. Подгорная, 8');
INSERT INTO "pickup_points" VALUES (3,'630370, г. Лесной, ул. Шоссейная, 24');
INSERT INTO "pickup_points" VALUES (4,'400562, г. Лесной, ул. Зеленая, 32');
INSERT INTO "pickup_points" VALUES (5,'614510, г. Лесной, ул. Маяковского, 47');
INSERT INTO "pickup_points" VALUES (6,'410542, г. Лесной, ул. Светлая, 46');
INSERT INTO "pickup_points" VALUES (7,'620839, г. Лесной, ул. Цветочная, 8');
INSERT INTO "pickup_points" VALUES (8,'443890, г. Лесной, ул. Коммунистическая, 1');
INSERT INTO "pickup_points" VALUES (9,'603379, г. Лесной, ул. Спортивная, 46');
INSERT INTO "pickup_points" VALUES (10,'603721, г. Лесной, ул. Гоголя, 41');
INSERT INTO "pickup_points" VALUES (11,'410172, г. Лесной, ул. Северная, 13');
INSERT INTO "pickup_points" VALUES (12,'614611, г. Лесной, ул. Молодежная, 50');
INSERT INTO "pickup_points" VALUES (13,'454311, г.Лесной, ул. Новая, 19');
INSERT INTO "pickup_points" VALUES (14,'660007, г.Лесной, ул. Октябрьская, 19');
INSERT INTO "pickup_points" VALUES (15,'603036, г. Лесной, ул. Садовая, 4');
INSERT INTO "pickup_points" VALUES (16,'394060, г.Лесной, ул. Фрунзе, 43');
INSERT INTO "pickup_points" VALUES (17,'410661, г. Лесной, ул. Школьная, 50');
INSERT INTO "pickup_points" VALUES (18,'625590, г. Лесной, ул. Коммунистическая, 20');
INSERT INTO "pickup_points" VALUES (19,'625683, г. Лесной, ул. 8 Марта');
INSERT INTO "pickup_points" VALUES (20,'450983, г.Лесной, ул. Комсомольская, 26');
INSERT INTO "pickup_points" VALUES (21,'394782, г. Лесной, ул. Чехова, 3');
INSERT INTO "pickup_points" VALUES (22,'603002, г. Лесной, ул. Дзержинского, 28');
INSERT INTO "pickup_points" VALUES (23,'450558, г. Лесной, ул. Набережная, 30');
INSERT INTO "pickup_points" VALUES (24,'344288, г. Лесной, ул. Чехова, 1');
INSERT INTO "pickup_points" VALUES (25,'614164, г.Лесной,  ул. Степная, 30');
INSERT INTO "pickup_points" VALUES (26,'394242, г. Лесной, ул. Коммунистическая, 43');
INSERT INTO "pickup_points" VALUES (27,'660540, г. Лесной, ул. Солнечная, 25');
INSERT INTO "pickup_points" VALUES (28,'125837, г. Лесной, ул. Шоссейная, 40');
INSERT INTO "pickup_points" VALUES (29,'125703, г. Лесной, ул. Партизанская, 49');
INSERT INTO "pickup_points" VALUES (30,'625283, г. Лесной, ул. Победы, 46');
INSERT INTO "pickup_points" VALUES (31,'614753, г. Лесной, ул. Полевая, 35');
INSERT INTO "pickup_points" VALUES (32,'426030, г. Лесной, ул. Маяковского, 44');
INSERT INTO "pickup_points" VALUES (33,'450375, г. Лесной ул. Клубная, 44');
INSERT INTO "pickup_points" VALUES (34,'625560, г. Лесной, ул. Некрасова, 12');
INSERT INTO "pickup_points" VALUES (35,'630201, г. Лесной, ул. Комсомольская, 17');
INSERT INTO "pickup_points" VALUES (36,'190949, г. Лесной, ул. Мичурина, 26');
INSERT INTO "roles" VALUES (1,'Администратор');
INSERT INTO "roles" VALUES (2,'Менеджер');
INSERT INTO "roles" VALUES (3,'Авторизированный клиент');
INSERT INTO "suppliers" VALUES (1,'Kari');
INSERT INTO "suppliers" VALUES (2,'Обувь для вас');
INSERT INTO "units" VALUES (1,'шт.');
INSERT INTO "users" VALUES (1,1,'Никифорова Весения Николаевна','94d5ous@gmail.com','uzWC67');
INSERT INTO "users" VALUES (2,1,'Сазонов Руслан Германович','uth4iz@mail.com','2L6KZG');
INSERT INTO "users" VALUES (3,1,'Одинцов Серафим Артёмович','yzls62@outlook.com','JlFRCZ');
INSERT INTO "users" VALUES (4,2,'Степанов Михаил Артёмович','1diph5e@tutanota.com','8ntwUp');
INSERT INTO "users" VALUES (5,2,'Ворсин Петр Евгеньевич','tjde7c@yahoo.com','YOyhfR');
INSERT INTO "users" VALUES (6,2,'Старикова Елена Павловна','wpmrc3do@tutanota.com','RSbvHv');
INSERT INTO "users" VALUES (7,3,'Михайлюк Анна Вячеславовна','5d4zbu@tutanota.com','rwVDh9');
INSERT INTO "users" VALUES (8,3,'Ситдикова Елена Анатольевна','ptec8ym@yahoo.com','LdNyos');
INSERT INTO "users" VALUES (9,3,'Ворсин Петр Евгеньевич','1qz4kw@mail.com','gynQMT');
INSERT INTO "users" VALUES (10,3,'Старикова Елена Павловна','4np6se@mail.com','AtnDjr');
COMMIT;
