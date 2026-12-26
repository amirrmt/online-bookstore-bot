-- Real book metadata from publisher listings (see DATA_SOURCES.md).
-- All inventory, IRR prices, customer data and transactional records are fictional.
-- Run once on a newly created schema, as the schema owner.
BEGIN;
INSERT INTO publisher(name, phone_number, website_url) VALUES
('Avery', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Signet', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Penguin Classics', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Random House Trade Paperbacks', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Bantam', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Ballantine Books', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Viking', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/'),
('Penguin Books', '+1-800-733-3000', 'https://www.penguinrandomhouse.com/');

INSERT INTO author(first_name, last_name, biography) VALUES
('James','Clear','Writer focused on habits and incremental improvement.'),
('George','Orwell','English novelist and essayist.'),
('Jane','Austen','English novelist known for social observation and irony.'),
('Mary','Shelley','English novelist and an important figure in Gothic literature.'),
('Dalai','Lama','Tibetan Buddhist spiritual leader and Nobel Peace Prize recipient.'),
('Desmond','Tutu','South African archbishop and Nobel Peace Prize recipient.'),
('Douglas Carlton','Abrams','Author and editor who collaborated on The Book of Joy.'),
('Charles','Duhigg','American journalist and author.'),
('Stephen','Hawking','Physicist known for his work on cosmology and black holes.'),
('Andy','Weir','American science fiction novelist.'),
('Matt','Haig','British novelist and nonfiction writer.'),
('Adam','Grant','Psychologist and writer on organizational behavior.');

INSERT INTO category(name,description,parent_category_id) VALUES
('Fiction','Imagined narratives',NULL),
('Nonfiction','Writing about factual subjects',NULL),
('Classic fiction','Influential works of literature',1),
('Science fiction','Speculative stories involving science',1),
('Dystopian fiction','Fiction about imagined oppressive societies',1),
('Gothic fiction','Atmospheric fiction involving mystery or horror',1),
('Personal development','Habits, thinking, and personal growth',2),
('Psychology','Human behavior and cognition',2),
('Popular science','Science for general readers',2),
('Spirituality','Reflection on meaning and wellbeing',2),
('Contemporary fiction','Modern literary and popular fiction',1),
('Romance','Stories centered on relationships',1);

INSERT INTO book(publisher_id,isbn,title,edition_number,publication_year,page_count,language,description,current_price,available_quantity,status) VALUES
(1,'9780735211292','Atomic Habits',1,2018,320,'English','A practical exploration of small improvements and lasting habits.',8500000,18,'active'),
(2,'9780451524935','1984',1,1950,352,'English','A dystopian novel about authoritarian power, surveillance and truth.',3600000,11,'active'),
(2,'9780451526342','Animal Farm',1,2004,176,'English','An allegorical tale about revolution and the corruption of power.',2800000,15,'active'),
(3,'9780141439518','Pride and Prejudice',1,2002,448,'English','A novel about social expectations, family and mistaken judgments.',4300000,9,'active'),
(3,'9780141439471','Frankenstein',3,2003,352,'English','A Gothic novel about creation, responsibility and isolation.',4100000,7,'active'),
(1,'9780399185045','The Book of Joy',1,2016,384,'English','A conversation about finding joy in difficult circumstances.',7900000,8,'active'),
(4,'9780812981605','The Power of Habit',1,2014,416,'English','An examination of how habits form and influence behavior.',6900000,12,'active'),
(5,'9780553380163','A Brief History of Time',1,1998,240,'English','An introduction to cosmology, time and black holes.',5800000,0,'active'),
(6,'9780553418026','The Martian',1,2014,416,'English','A stranded astronaut uses science and ingenuity to survive on Mars.',6300000,14,'active'),
(7,'9780525559474','The Midnight Library',1,2020,304,'English','A novel about choices, regret and alternate paths through life.',7100000,6,'active'),
(6,'9780593135204','Project Hail Mary',1,2021,496,'English','A science fiction adventure about a difficult mission to save Earth.',8900000,4,'active'),
(8,'9781984878120','Think Again',1,2023,320,'English','A study of intellectual flexibility and reconsidering assumptions.',6700000,10,'active');

INSERT INTO book_author(book_id,author_id,display_order) VALUES
(1,1,1),(2,2,1),(3,2,1),(4,3,1),(5,4,1),
(6,5,1),(6,6,2),(6,7,3),(7,8,1),(8,9,1),
(9,10,1),(10,11,1),(11,10,1),(12,12,1);
INSERT INTO book_category(book_id,category_id) VALUES
(1,2),(1,7),(1,8),(2,1),(2,3),(2,5),(3,1),(3,3),(3,5),
(4,1),(4,3),(4,12),(5,1),(5,3),(5,4),(5,6),(6,2),(6,10),
(7,2),(7,7),(7,8),(8,2),(8,9),(9,1),(9,4),(10,1),(10,11),
(11,1),(11,4),(12,2),(12,7),(12,8);

-- Demonstration only: reserved example.com email domains and invented contact details.
-- These tables are never exposed to the public bot.
INSERT INTO customer(first_name,last_name,mobile_number,email,password_hash,registered_on,status) VALUES
('Demo','Customer One','00000000001','demo1@example.com','DEMO_DISABLED_NOT_A_CREDENTIAL','2026-01-10','active'),
('Demo','Customer Two','00000000002','demo2@example.com','DEMO_DISABLED_NOT_A_CREDENTIAL','2026-02-11','active'),
('Demo','Customer Three','00000000003',NULL,'DEMO_DISABLED_NOT_A_CREDENTIAL','2026-03-12','inactive');
INSERT INTO customer_address(customer_id,label,recipient_name,recipient_phone,province,city,street,building_number,unit,postal_code,status) VALUES
(1,'Demo home','Demo Customer One','00000000001','Tehran','Tehran','Fictional Example Street','1','1','0000000001','active'),
(2,'Demo home','Demo Customer Two','00000000002','Fars','Shiraz','Fictional Example Street','2',NULL,'0000000002','active'),
(3,'Demo home','Demo Customer Three','00000000003','Isfahan','Isfahan','Fictional Example Street','3',NULL,'0000000003','inactive');
INSERT INTO orders(customer_id,address_id,placed_at,payment_deadline,status,shipping_fee,canceled_at,cancellation_reason,
delivery_recipient_name,delivery_recipient_phone,delivery_province,delivery_city,delivery_street,delivery_building_number,delivery_unit,delivery_postal_code)
SELECT v.customer_id,v.customer_id,v.placed_at,v.placed_at + INTERVAL '30 minutes',v.status,v.shipping_fee,v.canceled_at,v.cancel_reason,
    a.recipient_name,a.recipient_phone,a.province,a.city,a.street,a.building_number,a.unit,a.postal_code
FROM (VALUES
    (1,TIMESTAMP '2026-10-01 10:00','delivered',350000::NUMERIC,NULL::TIMESTAMP,NULL::TEXT),
    (2,TIMESTAMP '2026-10-02 11:00','paid',350000::NUMERIC,NULL,NULL),
    (1,TIMESTAMP '2026-10-03 12:00','pending_payment',350000::NUMERIC,NULL,NULL),
    (3,TIMESTAMP '2026-10-04 09:00','canceled',350000::NUMERIC,TIMESTAMP '2026-10-04 09:30','Demo expired order')
) AS v(customer_id,placed_at,status,shipping_fee,canceled_at,cancel_reason)
JOIN customer_address a ON a.customer_id = v.customer_id
ORDER BY v.placed_at;
INSERT INTO order_item(order_id,line_number,book_id,quantity,unit_price) VALUES
(1,1,1,1,8500000),(1,2,3,1,2800000),(2,1,9,2,6300000),
(3,1,4,1,4300000),(4,1,8,1,5800000);
INSERT INTO payment(order_id,created_at,amount,status,resolved_at,gateway_reference) VALUES
(1,'2026-10-01 10:02',11650000,'successful','2026-10-01 10:03','DEMO-PAY-001'),
(2,'2026-10-02 11:03',12950000,'failed','2026-10-02 11:04',NULL),
(2,'2026-10-02 11:05',12950000,'successful','2026-10-02 11:06','DEMO-PAY-002'),
(3,'2026-10-03 12:01',4650000,'pending',NULL,NULL),
(4,'2026-10-04 09:10',6150000,'failed','2026-10-04 09:11',NULL);
INSERT INTO shipment(order_id,carrier_name,tracking_code,dispatched_at,status,delivered_at) VALUES
(1,'Demo Carrier','DEMO-TRACK-001','2026-10-02 08:00','delivered','2026-10-03 14:00');
COMMIT;
