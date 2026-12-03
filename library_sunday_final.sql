/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.20-11.8.9-MariaDB, for debian-linux-gnu (aarch64)
--
-- Host: localhost    Database: library
-- ------------------------------------------------------
-- Server version	11.8.9-MariaDB-0+deb13u1 from Debian

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `AccessStatus`
--

DROP TABLE IF EXISTS `AccessStatus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `AccessStatus` (
  `statusID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `status` varchar(50) NOT NULL,
  PRIMARY KEY (`statusID`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `AccessStatus`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `AccessStatus` WRITE;
/*!40000 ALTER TABLE `AccessStatus` DISABLE KEYS */;
INSERT INTO `AccessStatus` VALUES
(1,'PendingReview'),
(2,'Approved'),
(3,'Restricted'),
(4,'Requested'),
(5,'Rejected');
/*!40000 ALTER TABLE `AccessStatus` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `Collection`
--

DROP TABLE IF EXISTS `Collection`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `Collection` (
  `collectionID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`collectionID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Collection`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `Collection` WRITE;
/*!40000 ALTER TABLE `Collection` DISABLE KEYS */;
INSERT INTO `Collection` VALUES
(1,'Field Recordings','Audio recordings of songs, stories and language made during field trips.'),
(2,'Photographic Collection','Photographs of people, places and events.'),
(3,'Woven Objects','Baskets, bags and mats made from plant fibre.'),
(4,'Maps and Plans','Hand drawn and printed maps of Country.'),
(5,'Manuscripts','Handwritten notes, diaries and records.'),
(6,'Language Materials','Word lists, grammars and teaching materials.'),
(7,'Artefacts','Tools, shields and other made objects.'),
(8,'Oral Histories','Recorded interviews about family and community history.'),
(9,'Correspondence','Letters to and from government and mission offices.'),
(10,'Educational Materials','Teaching resources produced with communities.');
/*!40000 ALTER TABLE `Collection` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `Community`
--

DROP TABLE IF EXISTS `Community`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `Community` (
  `communityID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `region` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`communityID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Community`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `Community` WRITE;
/*!40000 ALTER TABLE `Community` DISABLE KEYS */;
INSERT INTO `Community` VALUES
(1,'Community A','Central Queensland'),
(2,'Community B','Central Queensland'),
(3,'Community C','Far North Queensland'),
(4,'Community D','Darling Downs South West'),
(5,'Community E','Bundaberg Burnett'),
(6,'Community F','Fraser Coast'),
(7,'Community G','Fraser Coast'),
(8,'Community H','North West Queensland'),
(9,'Community I','Mackay Isaac Whitsunday'),
(10,'Community J','North Queensland');
/*!40000 ALTER TABLE `Community` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `CulturalProtocol`
--

DROP TABLE IF EXISTS `CulturalProtocol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `CulturalProtocol` (
  `protocolID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `label` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`protocolID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `CulturalProtocol`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `CulturalProtocol` WRITE;
/*!40000 ALTER TABLE `CulturalProtocol` DISABLE KEYS */;
INSERT INTO `CulturalProtocol` VALUES
(1,'Contains people who have died','Includes images, voices or names of people who have passed away.'),
(2,'Secret or sacred','Contains secret or sacred knowledge that is not for public viewing.'),
(3,'Women only','To be seen and used only by women of the community.'),
(4,'Men only','To be seen and used only by men of the community.'),
(5,'Community use only','Not for use outside the community.'),
(6,'Not for commercial use','May be viewed and shared, but not used to make money.'),
(7,'Attribution required','Credit the community whenever this item is used.'),
(8,'Seasonal','Only to be viewed or used at certain times of year.'),
(9,'Family only','To be seen only by the family it relates to.'),
(10,'Not verified by community','Details have not yet been checked by the community.');
/*!40000 ALTER TABLE `CulturalProtocol` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `Role`
--

DROP TABLE IF EXISTS `Role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `Role` (
  `roleID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(50) NOT NULL,
  PRIMARY KEY (`roleID`),
  UNIQUE KEY `uq_role_title` (`title`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Role`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `Role` WRITE;
/*!40000 ALTER TABLE `Role` DISABLE KEYS */;
INSERT INTO `Role` VALUES
(1,'Admin'),
(2,'Elder'),
(3,'Library Staff'),
(4,'Public User');
/*!40000 ALTER TABLE `Role` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `User`
--

DROP TABLE IF EXISTS `User`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `User` (
  `userID` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `roleID` int(10) unsigned NOT NULL,
  `firstName` varchar(100) NOT NULL,
  `lastName` varchar(100) NOT NULL,
  `traditionalName` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password_hash` varchar(255) NOT NULL,
  PRIMARY KEY (`userID`),
  UNIQUE KEY `uq_email` (`email`),
  KEY `fk_user_role` (`roleID`),
  CONSTRAINT `fk_user_role` FOREIGN KEY (`roleID`) REFERENCES `Role` (`roleID`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `User`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `User` WRITE;
/*!40000 ALTER TABLE `User` DISABLE KEYS */;
INSERT INTO `User` VALUES
(1,1,'Sarah','Mitchell',NULL,'sarah.mitchell@library.example.edu.au',''),
(2,3,'Daniel','Ng',NULL,'daniel.ng@library.example.edu.au',''),
(3,3,'Priya','Raman',NULL,'priya.raman@library.example.edu.au',''),
(4,2,'Margaret','Walker','[Traditional name]','margaret.walker@example.com',''),
(5,2,'Thomas','Bennett',NULL,'thomas.bennett@example.com',''),
(6,2,'Rose','Clarke','[Traditional name]','rose.clarke@example.com',''),
(7,2,'Henry','Morgan',NULL,'henry.morgan@example.com',''),
(8,2,'June','Patterson','[Traditional name]','june.patterson@example.com',''),
(9,4,'Arthur','Kelly',NULL,'arthur.kelly@example.com',''),
(10,4,'Ellen','Hughes',NULL,'ellen.hughes@example.com',''),
(11,1,'Jamie','Dodd',NULL,'n12242365@qut.edu.au',''),
(12,1,'Adam','Smith',NULL,'n12926302@qut.edu.au',''),
(13,1,'Wendy','Vu',NULL,'n10801537@qut.edu.au','');
/*!40000 ALTER TABLE `User` ENABLE KEYS */;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-11-29 15:47:31
