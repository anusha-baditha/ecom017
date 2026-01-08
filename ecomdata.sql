-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: ecom017
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `addreview`
--

DROP TABLE IF EXISTS `addreview`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `addreview` (
  `reviewid` int unsigned NOT NULL AUTO_INCREMENT,
  `rating` enum('1','2','3','4','5') NOT NULL,
  `reviewtext` longtext,
  `itemid` binary(16) NOT NULL,
  `userid` binary(16) NOT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`reviewid`),
  KEY `itemid` (`itemid`),
  KEY `userid` (`userid`),
  CONSTRAINT `addreview_ibfk_1` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`),
  CONSTRAINT `addreview_ibfk_2` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `addreview`
--

LOCK TABLES `addreview` WRITE;
/*!40000 ALTER TABLE `addreview` DISABLE KEYS */;
INSERT INTO `addreview` VALUES (1,'4','good quality',_binary '5º)\Û\‚\'\πø #Lê]\Ó',_binary '’æ˚o\‡å\πø #Lê]\Ó','2026-01-06 11:02:06'),(2,'4','good quality',_binary '5º)\Û\‚\'\πø #Lê]\Ó',_binary '’æ˚o\‡å\πø #Lê]\Ó','2026-01-06 11:02:33'),(3,'5','dfghjkl',_binary '5º)\Û\‚\'\πø #Lê]\Ó',_binary '’æ˚o\‡å\πø #Lê]\Ó','2026-01-06 11:34:50');
/*!40000 ALTER TABLE `addreview` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminid` binary(16) NOT NULL,
  `username` varchar(30) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `userpassword` varbinary(255) NOT NULL,
  `useraddress` varchar(255) NOT NULL,
  `agree` enum('on','off') DEFAULT NULL,
  `filename` varchar(15) DEFAULT NULL,
  `phone` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`adminid`),
  UNIQUE KEY `useremail` (`useremail`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES (_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','anusha','anusha@codegnan.com',_binary '$2b$12$q2jckA9p3Y9Y8aBOU9tOFusgvIZZqS6kv3I63ruFbpDzYL56D8bQS','vijayawada pb siddhartha nagar 78-90','on','U4zV6w.png','565656');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `itemid` binary(16) NOT NULL,
  `item_name` varchar(255) NOT NULL,
  `item_about` longtext,
  `item_desc` longtext,
  `item_cost` decimal(20,4) DEFAULT NULL,
  `item_quantity` bigint DEFAULT NULL,
  `item_category` enum('home_appliences','fashion','electronics','grocery','toys','sports') DEFAULT NULL,
  `added_by` binary(16) NOT NULL,
  `filename` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`itemid`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary '\ÿY\‚&\πø #Lê]\Ó','Cast Car Toy','Our mini car set was made to survive drops, wild play and endless use. Buy once and enjoy for years.','Small Racing Movie Vehicle Car for Exciting Playtime Adventures for Kid',350.0000,2,'toys',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','A1{A3x.jpg'),(_binary '5º)\Û\‚\'\πø #Lê]\Ó','Alan Jones Clothing Women\'s Solid Zipper Hooded Sweatshirt | Front Zip, Ribbed Hem, Lined Hood, Casual Winter Wear','Premium Cotton Blend Fabric ‚Äì Crafted from a cozy and durable 60% cotton, 40% polyester blend that provides warmth, breathability, and long-lasting comfort.\r\nStylish Solid Color Design ‚Äì Minimalist yet fashionable solid hue makes it easy to pair with jeans, joggers, or leggings for a clean, everyday look.','Product details\r\nMaterial composition60% Cotton, 40% Polyester\r\nSleeve typeLong Sleeve\r\nMaterial typeCotton\r\nFit typeRegular\r\nLengthStandard Length\r\nNeck styleHooded Neck\r\nCountry of OriginIndia',657.0000,500,'fashion',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','H1bR1b.jpg'),(_binary 'eÑâf\‚&\πø #Lê]\Ó','Global Grabbers New 25 Centimetre Meditating Sitting Buddha Statue showpiece Idol Home Decor Items for Living Room and Gifts (1, Orange Black)','About this item\r\nMaterial : Made from best in market highest grade Polyresin material which is light in weight and gives beautiful finish\r\nAppearance and benifits : This Buddha statue in meditating pose catches everyone\'s eyes with its peaceful expressions and unique design do not miss the chance to give a space to this beautiful Buddha statue in your house or office it will make you feel peaceful and relaxed placing this Buddha statue relieves stress and anxiety and increases your productivity\r\nColour - The colours used to paint this statue are handpicked by the experts they provide a vibrant look to the statue and are long lasting making your space look beautiful\r\nSize - The size of this Buddha statue is (L x W x H): 18.5 cm x 8 cm x 25 cm best suited for gift or placing as a home decor piece in home, office, shop or garden','Theme	Home decor and Gifts\r\nBrand	Global Grabbers\r\nColour	Multicolour\r\nStyle	Meditation\r\nMaterial	polyresin\r\nOccasion	Anniversary, Birthday, Diwali, Thanksgiving, Wedding And Engagement\r\nProduct Dimensions	18.5L x 8W x 25H Centimeters\r\nCartoon Character	LORD BUDDHA\r\nSpecific Uses For Product	Indoor\r\nProduct Dimensions	8D x 18.5W x 25H Centimeters',378.0000,5000,'fashion',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','G0iJ8c.jpg'),(_binary 'Ä\“TX\‚\'\πø #Lê]\Ó','Boldfit Gym Bags for Men Compact Sports Duffle for Women Unisex Duffle Bag for Carry & Travel Adjustable for Shoes Towel Duffel Sports Bag','Top Brand\r\n\r\nBoldfit\r\n\r\n\r\n87% positive ratings from 100K+ customers\r\n\r\n\r\n100K+ recent orders from this brand\r\n\r\n\r\n7+ years on Amazon','VERSATILE GYM AND TRAVEL BAG: The Boldfit Crossbody duffel bag for gym is designed for both men and women who need a reliable and stylish bag for the gym or travel. Featuring multiple compartments, it provides ample space for your workout gear, travel essentials, and more. Perfect for gym sessions, weekend trips, or daily commutes, this duffel bags for gym ensures you stay organized and prepared wherever you go.',299.0000,4900,'sports',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','W2lN0u.jpg'),(_binary 'ë˛o∫\€\‹\æB #Lê]\Ó','abc','8 mode settings: combination, in waves, sequential, slo glo, chasing/flash, slow fade, twinkle/flash and steady on.','Colour	Warm White\r\nBrand	Quace\r\nIndoor/Outdoor Usage	Indoor, Outdoor\r\nSpecial Feature	Eco Friendly, Waterproof, Power-Saving\r\nLight Source Type',300.0000,10000,'home_appliences',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','W3cQ5e.jpeg'),(_binary '¶\ÂMß\‚&\πø #Lê]\Ó','Honeywell 7-in-1 TypeC Docking Station with 4K HDMI,1xUSB 3.0, 2xUSB 2.0 & TypeC 3.0 PD 100W Charging Port, SD & Micro SD Slot,for All Type C Devices- MacBook,Laptop, Thunderbolt 3,PC,3 Years Warranty','About this item\r\n7-in-1 Type C dock turns a single USB-C port into 7 ports , connectivity via Type C Cable for multi-purpose use such as data transfer, charging, hassle-free connectivity & ultimate video & audio transmission through HDMI.\r\nType C 3.0 port supports PD charging 100W.USB 3.0 provides data transfer speed of upto 5GBPS','Brand	Honeywell\r\nColour	Silver\r\nHardware Interface	HDMI, MicroSD, USB 2.0, USB 3.0\r\nSpecial Feature	Play, Plug\r\nCompatible Devices	MacBoo',500.0000,500,'electronics',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','E6xO4a.webp'),(_binary '\ÂZ0\‚&\πø #Lê]\Ó','Simplify Foods Cashew & Moringa Instant Soup | Made with 52% Real Moringa Pulp | Pack of 1 (Makes 500ml) | Just Add Hot Water | No Cooking Required | Clean Label | 0% Additives or Preservatives','About this item\r\nPack of 40gm - Cashew & Moringa Soup| Ready to Eat Instant Food Mix with authentic flavours, and 0% preservatives or additives!\r\nDirections: Add soup powder to ~ 500ml of hot water|Stir continuously while adding water to avoid any lumps | Add more water if needed and enjoy! Chef\'s note: Adjust water based on required consistency. Add salt/pepper to suit your palate.','Brand	Simplify\r\nFlavour	Cashew & Moringa Soup\r\nItem Form	Dry\r\nPackage Information	Box\r\nNumber of Items	1\r\nThis is a Vegetarian product',200.0000,40000,'grocery',_binary '˙ù\ÿ4\⁄E\æB #Lê]\Ó','R4nD2{.jpg');
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `order_id` int unsigned DEFAULT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `item_name` longtext,
  `item_price` decimal(10,2) NOT NULL,
  `quantity` int unsigned DEFAULT NULL,
  `subtotal` decimal(10,2) DEFAULT NULL,
  `item_category` enum('home_appliences','fashion','electronics','grocery','toys','sports') DEFAULT NULL,
  `img_name` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `itemid` (`itemid`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,_binary 'eÑâf\‚&\πø #Lê]\Ó','Global Grabbers New 25 Centimetre Meditating Sitting Buddha Statue showpiece Idol Home Decor Items for Living Room and Gifts (1, Orange Black)',378.00,1,378.00,'fashion','G0iJ8c.jpg'),(2,1,_binary 'Ä\“TX\‚\'\πø #Lê]\Ó','Boldfit Gym Bags for Men Compact Sports Duffle for Women Unisex Duffle Bag for Carry & Travel Adjustable for Shoes Towel Duffel Sports Bag',299.00,1,299.00,'sports','W2lN0u.jpg'),(3,1,_binary '¶\ÂMß\‚&\πø #Lê]\Ó','Honeywell 7-in-1 TypeC Docking Station with 4K HDMI,1xUSB 3.0, 2xUSB 2.0 & TypeC 3.0 PD 100W Charging Port, SD & Micro SD Slot,for All Type C Devices- MacBook,Laptop, Thunderbolt 3,PC,3 Years Warranty',500.00,1,500.00,'electronics','E6xO4a.webp'),(4,2,_binary 'ë˛o∫\€\‹\æB #Lê]\Ó','abc',300.00,1,300.00,'home_appliences','W3cQ5e.jpeg'),(5,3,_binary '\ÿY\‚&\πø #Lê]\Ó','Cast Car Toy',350.00,1,350.00,'toys','A1{A3x.jpg'),(6,3,_binary '5º)\Û\‚\'\πø #Lê]\Ó','Alan Jones Clothing Women\'s Solid Zipper Hooded Sweatshirt | Front Zip, Ribbed Hem, Lined Hood, Casual Winter Wear',657.00,1,657.00,'fashion','H1bR1b.jpg'),(7,4,_binary '\ÂZ0\‚&\πø #Lê]\Ó','Simplify Foods Cashew & Moringa Instant Soup | Made with 52% Real Moringa Pulp | Pack of 1 (Makes 500ml) | Just Add Hot Water | No Cooking Required | Clean Label | 0% Additives or Preservatives',200.00,1,200.00,'grocery','R4nD2{.jpg'),(8,5,_binary '¶\ÂMß\‚&\πø #Lê]\Ó','Honeywell 7-in-1 TypeC Docking Station with 4K HDMI,1xUSB 3.0, 2xUSB 2.0 & TypeC 3.0 PD 100W Charging Port, SD & Micro SD Slot,for All Type C Devices- MacBook,Laptop, Thunderbolt 3,PC,3 Years Warranty',500.00,1,500.00,'electronics','E6xO4a.webp'),(9,6,_binary '5º)\Û\‚\'\πø #Lê]\Ó','Alan Jones Clothing Women\'s Solid Zipper Hooded Sweatshirt | Front Zip, Ribbed Hem, Lined Hood, Casual Winter Wear',657.00,1,657.00,'fashion','H1bR1b.jpg');
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `razorpay_orderid` varchar(100) DEFAULT NULL,
  `razorpay_paymentid` varchar(100) DEFAULT NULL,
  `user` binary(16) DEFAULT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `delivery` decimal(10,2) NOT NULL,
  `tax` decimal(10,2) NOT NULL,
  `grand_total` decimal(10,2) DEFAULT NULL,
  `status` varchar(30) DEFAULT 'paid',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user` (`user`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'order_Ryu53FJUDLFC1R','pay_Ryu5JAgnVrY2jx',_binary '’æ˚o\‡å\πø #Lê]\Ó',1177.00,40.00,58.85,1275.85,'paid','2026-01-02 11:31:06'),(2,'order_S0V1WEj0J6xXV5','pay_S0V1mEjGBfyATz',_binary '’æ˚o\‡å\πø #Lê]\Ó',300.00,40.00,15.00,355.00,'paid','2026-01-06 12:18:29'),(3,'order_S0V35cwaDuJ12T','pay_S0V3KYvt0DMI80',_binary '’æ˚o\‡å\πø #Lê]\Ó',1007.00,40.00,50.35,1097.35,'paid','2026-01-06 12:19:58'),(4,'order_S0VDXPBVxPymCX','pay_S0VDlY1mEIjO45',_binary '’æ˚o\‡å\πø #Lê]\Ó',200.00,40.00,10.00,250.00,'paid','2026-01-06 12:29:50'),(5,'order_S0VF04GC8y6ip1','pay_S0VFJpI56J7oFk',_binary '’æ˚o\‡å\πø #Lê]\Ó',500.00,40.00,25.00,565.00,'paid','2026-01-06 12:31:18'),(6,'order_S0VJK7g00wrlmh','pay_S0VJa2nYNBV7w2',_binary '’æ˚o\‡å\πø #Lê]\Ó',657.00,40.00,32.85,729.85,'paid','2026-01-06 12:35:20');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userdata`
--

DROP TABLE IF EXISTS `userdata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userdata` (
  `userid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `password` varbinary(255) NOT NULL,
  `gender` enum('male','female','other') DEFAULT NULL,
  `phone_num` varchar(10) NOT NULL,
  `address` text NOT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`),
  UNIQUE KEY `phone_num` (`phone_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userdata`
--

LOCK TABLES `userdata` WRITE;
/*!40000 ALTER TABLE `userdata` DISABLE KEYS */;
INSERT INTO `userdata` VALUES (_binary '’æ˚o\‡å\πø #Lê]\Ó','anusha','anusha@codegnan.com',_binary '$2b$12$Gqyd07S5K5UHqID1uajFFu5ngIcdE9lLm5lhdWEHH9cGWsQWx9TvO','female','1231231','vijayawada pb siddhartha nagar 61-90-12');
/*!40000 ALTER TABLE `userdata` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-01-08 11:09:50
