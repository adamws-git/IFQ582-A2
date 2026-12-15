-- Complete LOCAL TEACHING DATABASE setup. Recreates tables in library.
-- Run once on a disposable local database; existing table data is replaced.
-- =====================================================================
-- schema.sql: Indigenous collections library database
--
-- Creates the `library` database and its 12 tables (16 foreign keys).
-- Builds empty tables only.
-- Run seed.sql to load the sample data.
--
--   mysql -u root -p < schema.sql
--   mysql -u root -p library < seed.sql
--
-- =====================================================================

CREATE DATABASE IF NOT EXISTS `library`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `library`;

-- Turn checks off so the tables can be dropped in any order.
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS RequestDecision;
DROP TABLE IF EXISTS AccessRequest;
DROP TABLE IF EXISTS Comment;
DROP TABLE IF EXISTS AccessDecision;
DROP TABLE IF EXISTS ItemCulturalProtocol;
DROP TABLE IF EXISTS ItemCommunity;
DROP TABLE IF EXISTS UserCommunity;
DROP TABLE IF EXISTS UserRole;
DROP TABLE IF EXISTS Item;
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS CulturalProtocol;
DROP TABLE IF EXISTS Collection;
DROP TABLE IF EXISTS Community;
DROP TABLE IF EXISTS RequestOutcome;
DROP TABLE IF EXISTS AccessStatus;
DROP TABLE IF EXISTS Role;

SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- 1. Lookup and parent tables (no foreign keys)
-- ---------------------------------------------------------------------

CREATE TABLE Role (
  roleID  INT UNSIGNED NOT NULL,
  title   VARCHAR(50)  NOT NULL,
  PRIMARY KEY (roleID),
  CONSTRAINT uq_role_title UNIQUE (title)
) ENGINE = InnoDB;

CREATE TABLE AccessStatus (
  statusID  INT UNSIGNED NOT NULL,
  status    VARCHAR(50)  NOT NULL,
  PRIMARY KEY (statusID),
  CONSTRAINT uq_accessstatus_status UNIQUE (status)
) ENGINE = InnoDB;

CREATE TABLE RequestOutcome (
  outcomeID  INT UNSIGNED NOT NULL,
  outcome    VARCHAR(50) NOT NULL,
  PRIMARY KEY (outcomeID),
  CONSTRAINT uq_requestoutcome_outcome UNIQUE (outcome)
) ENGINE = InnoDB;

CREATE TABLE Community (
  communityID  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name         VARCHAR(100) NOT NULL,
  region       VARCHAR(255) NULL,
  PRIMARY KEY (communityID)
) ENGINE = InnoDB;

CREATE TABLE Collection (
  collectionID  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  title         VARCHAR(100) NOT NULL,
  description   VARCHAR(255) NULL,
  image         VARCHAR(255) NULL,
  PRIMARY KEY (collectionID)
) ENGINE = InnoDB;

CREATE TABLE CulturalProtocol (
  protocolID   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  label        VARCHAR(100) NOT NULL,
  description  VARCHAR(255) NULL,
  PRIMARY KEY (protocolID)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 2. Child tables, dependent on above parents
-- ---------------------------------------------------------------------

CREATE TABLE User (
  userID           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  firstName        VARCHAR(100) NOT NULL,
  lastName         VARCHAR(100) NOT NULL,
  traditionalName  VARCHAR(100) NULL,
  email            VARCHAR(100) NULL,
  password_hash    VARCHAR(255) NOT NULL,
  PRIMARY KEY (userID),
  CONSTRAINT uq_user_email UNIQUE (email)
) ENGINE = InnoDB;

-- All new items start as PendingReview (statusID 1, seeded in seed.sql).
CREATE TABLE Item (
  itemID        INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  collectionID  INT UNSIGNED      NOT NULL,
  statusID      INT UNSIGNED      NOT NULL DEFAULT 1,
  title         VARCHAR(255)      NOT NULL,
  description   TEXT              NULL,
  creator       VARCHAR(255)      NULL,
  year          SMALLINT UNSIGNED NULL,
  circa         BOOLEAN           NOT NULL DEFAULT FALSE,
  format        VARCHAR(100)      NULL,
  image         VARCHAR(255)      NULL,
  PRIMARY KEY (itemID),
  CONSTRAINT chk_item_circa_needs_year CHECK (circa = FALSE OR year IS NOT NULL),
  CONSTRAINT fk_item_collection FOREIGN KEY (collectionID)
    REFERENCES Collection (collectionID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_item_status FOREIGN KEY (statusID)
    REFERENCES AccessStatus (statusID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 3. Junction tables (composite primary keys)
-- ---------------------------------------------------------------------

CREATE TABLE UserRole (
  userID  INT UNSIGNED NOT NULL,
  roleID  INT UNSIGNED NOT NULL,
  PRIMARY KEY (userID, roleID),
  CONSTRAINT fk_userrole_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_userrole_role FOREIGN KEY (roleID)
    REFERENCES Role (roleID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE UserCommunity (
  communityID  INT UNSIGNED NOT NULL,
  userID       INT UNSIGNED NOT NULL,
  PRIMARY KEY (communityID, userID),
  CONSTRAINT fk_usercommunity_community FOREIGN KEY (communityID)
    REFERENCES Community (communityID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_usercommunity_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB;

CREATE TABLE ItemCommunity (
  itemID                INT UNSIGNED NOT NULL,
  communityID           INT UNSIGNED NOT NULL,
  relationshipType      VARCHAR(50)  NOT NULL,
  traditionalName       VARCHAR(100) NULL,
  communityDescription  TEXT         NULL,
  PRIMARY KEY (itemID, communityID),
  CONSTRAINT fk_itemcommunity_item FOREIGN KEY (itemID)
    REFERENCES Item (itemID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_itemcommunity_community FOREIGN KEY (communityID)
    REFERENCES Community (communityID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE ItemCulturalProtocol (
  itemID      INT UNSIGNED NOT NULL,
  protocolID  INT UNSIGNED NOT NULL,
  PRIMARY KEY (itemID, protocolID),
  CONSTRAINT fk_itemprotocol_item FOREIGN KEY (itemID)
    REFERENCES Item (itemID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_itemprotocol_protocol FOREIGN KEY (protocolID)
    REFERENCES CulturalProtocol (protocolID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- 4. History tables (rows not edited by the app)
-- ---------------------------------------------------------------------

CREATE TABLE AccessDecision (
  decisionID       INT UNSIGNED NOT NULL AUTO_INCREMENT,
  itemID           INT UNSIGNED NOT NULL,
  userID           INT UNSIGNED NOT NULL,
  communityID      INT UNSIGNED NOT NULL,
  outcomeStatusID  INT UNSIGNED NOT NULL,
  date             DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  notes            TEXT         NULL,
  PRIMARY KEY (decisionID),
  CONSTRAINT fk_decision_item FOREIGN KEY (itemID)
    REFERENCES Item (itemID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_decision_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_decision_community FOREIGN KEY (communityID)
    REFERENCES Community (communityID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_decision_status FOREIGN KEY (outcomeStatusID)
    REFERENCES AccessStatus (statusID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE Comment (
  commentID    INT UNSIGNED NOT NULL AUTO_INCREMENT,
  userID       INT UNSIGNED NOT NULL,
  communityID  INT UNSIGNED NULL,
  itemID       INT UNSIGNED NOT NULL,
  body         TEXT         NOT NULL,
  postedAt     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (commentID),
  CONSTRAINT fk_comment_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_comment_community FOREIGN KEY (communityID)
    REFERENCES Community (communityID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_comment_item FOREIGN KEY (itemID)
    REFERENCES Item (itemID)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB;

CREATE TABLE AccessRequest (
  requestID   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  itemID      INT UNSIGNED NOT NULL,
  userID      INT UNSIGNED NOT NULL,
  requestedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  statement   VARCHAR(255) NOT NULL,
  PRIMARY KEY (requestID),
  CONSTRAINT fk_request_item FOREIGN KEY (itemID)
    REFERENCES Item (itemID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_request_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE RequestDecision (
  requestDecisionID INT UNSIGNED NOT NULL AUTO_INCREMENT,
  requestID   INT UNSIGNED NOT NULL,
  communityID INT UNSIGNED NOT NULL,
  userID      INT UNSIGNED NOT NULL,
  outcomeID   INT UNSIGNED NOT NULL,
  decidedAt   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  notes       VARCHAR(255),
  expiresAt   DATETIME,
  PRIMARY KEY (requestDecisionID),
  CONSTRAINT fk_requestdecision_request FOREIGN KEY (requestID)
    REFERENCES AccessRequest (requestID)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_requestdecision_community FOREIGN KEY (communityID)
    REFERENCES Community (communityID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_requestdecision_user FOREIGN KEY (userID)
    REFERENCES User (userID)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_requestdecision_outcome FOREIGN KEY (outcomeID)
    REFERENCES RequestOutcome (outcomeID)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;
-- =====================================================================
-- seed.sql: sample data for the Indigenous collections library
--
--   mysql -u root -p library < seed.sql
--
-- IDs are written out explicitly so the foreign keys and defaults
-- point at the right rows. AUTO_INCREMENT carries on from the
-- highest ID thereafter.
--
-- All seeded users have the same dev password:
--   library-dev-2026
-- (a Werkzeug scrypt hash, as made by generate_password_hash in views.py)
-- =====================================================================

USE `library`;

SET @dev_hash = 'scrypt:32768:8:1$fjdKGhJLP8mDuruk$9a5f7d379aa0021718b8a3b933fbbdc9cff1d9919cb983a9c450fafe4136d75cb95e9e341f9ed658aa4e8055d555e7a21d2710bf7d0703c8c3bcb6d79120f2bc';

START TRANSACTION;

-- ---------------------------------------------------------------------
-- Lookup and parent tables
-- ---------------------------------------------------------------------

INSERT INTO Role (roleID, title)
VALUES
    (1, 'Admin'),
    (2, 'Elder'),
    (3, 'Library Staff'),
    (4, 'Public User');

INSERT INTO AccessStatus (statusID, status)
VALUES
    (1, 'Pending review'),
    (2, 'Public'),
    (3, 'Restricted');

INSERT INTO RequestOutcome (outcomeID, outcome)
VALUES
    (1, 'Pending'),
    (2, 'Approved'),
    (3, 'Declined');

INSERT INTO Community (communityID, name, region)
VALUES
    (1, 'Community A', 'Central Queensland'),
    (2, 'Community B', 'Central Queensland'),
    (3, 'Community C', 'Far North Queensland'),
    (4, 'Community D', 'Darling Downs South West'),
    (5, 'Community E', 'Bundaberg Burnett'),
    (6, 'Community F', 'Fraser Coast'),
    (7, 'Community G', 'Fraser Coast'),
    (8, 'Community H', 'North West Queensland'),
    (9, 'Community I', 'Mackay Isaac Whitsunday'),
    (10, 'Community J', 'North Queensland');

INSERT INTO Collection (collectionID, title, description)
VALUES
    (1, 'Field Recordings', 'Audio recordings of songs, stories and language made during field trips.'),
    (2, 'Photographic Collection', 'Photographs of people, places and events.'),
    (3, 'Woven Objects', 'Baskets, bags and mats made from plant fibre.'),
    (4, 'Maps and Plans', 'Hand drawn and printed maps of Country.'),
    (5, 'Manuscripts', 'Handwritten notes, diaries and records.'),
    (6, 'Language Materials', 'Word lists, grammars and teaching materials.'),
    (7, 'Artefacts', 'Tools, shields and other made objects.'),
    (8, 'Oral Histories', 'Recorded interviews about family and community history.'),
    (9, 'Correspondence', 'Letters to and from government and mission offices.'),
    (10, 'Educational Materials', 'Teaching resources produced with communities.');

INSERT INTO CulturalProtocol (protocolID, label, description)
VALUES
    (1, 'Contains people who have died', 'Includes images, voices or names of people who have passed away.'),
    (2, 'Secret or sacred', 'Contains secret or sacred knowledge that is not for public viewing.'),
    (3, 'Women only', 'To be seen and used only by women of the community.'),
    (4, 'Men only', 'To be seen and used only by men of the community.'),
    (5, 'Community use only', 'Not for use outside the community.'),
    (6, 'Not for commercial use', 'May be viewed and shared, but not used to make money.'),
    (7, 'Attribution required', 'Credit the community whenever this item is used.'),
    (8, 'Seasonal', 'Only to be viewed or used at certain times of year.'),
    (9, 'Family only', 'To be seen only by the family it relates to.'),
    (10, 'Not verified by community', 'Details have not yet been checked by the community.');

-- ---------------------------------------------------------------------
-- Users: 1, 11 to 13 Admin; 2 and 3 Library Staff; 4 to 10 Elders
-- ---------------------------------------------------------------------

INSERT INTO User (userID, firstName, lastName, traditionalName, email, password_hash)
VALUES
    (1, 'Sarah', 'Mitchell', NULL, 'sarah.mitchell@library.example.edu.au', @dev_hash),
    (2, 'Daniel', 'Ng', NULL, 'daniel.ng@library.example.edu.au', @dev_hash),
    (3, 'Priya', 'Raman', NULL, 'priya.raman@library.example.edu.au', @dev_hash),
    (4, 'Margaret', 'Walker', '[Traditional name]', 'margaret.walker@example.com', @dev_hash),
    (5, 'Thomas', 'Bennett', NULL, 'thomas.bennett@example.com', @dev_hash),
    (6, 'Rose', 'Clarke', '[Traditional name]', 'rose.clarke@example.com', @dev_hash),
    (7, 'Henry', 'Morgan', NULL, 'henry.morgan@example.com', @dev_hash),
    (8, 'June', 'Patterson', '[Traditional name]', 'june.patterson@example.com', @dev_hash),
    (9, 'Arthur', 'Kelly', NULL, 'arthur.kelly@example.com', @dev_hash),
    (10, 'Ellen', 'Hughes', NULL, 'ellen.hughes@example.com', @dev_hash),
    (11, 'Jamie', 'Dodd', NULL, 'n12242365@qut.edu.au', @dev_hash),
    (12, 'Adam', 'Smith', NULL, 'n12926302@qut.edu.au', @dev_hash),
    (13, 'Wendy', 'Vu', NULL, 'n10801537@qut.edu.au', @dev_hash),
    (14, 'Grace', 'Turner', NULL, 'grace.turner@example.com', @dev_hash),
    (15, 'Oliver', 'Shaw', NULL, 'oliver.shaw@example.com', @dev_hash);

-- ---------------------------------------------------------------------
-- Items. statusID matches each item's decisions under the most
-- restrictive rule. circa = TRUE replaces placeholder values like 1 January.
-- ---------------------------------------------------------------------

INSERT INTO Item (itemID, collectionID, statusID, title, description, creator, year, circa, format, image)
VALUES
    (1, 3, 2, 'Woven fibre basket', 'Basket hand woven from plant fibre.', 'Unknown maker', 1935, TRUE, 'Physical object', 'item001.jpg'),
    (2, 1, 2, 'Field recording, river valley', 'Audio recording of songs and stories.', 'Recorded by J. Harris', 1962, FALSE, 'Sound recording', 'item002.jpg'),
    (3, 1, 3, 'Ceremony recording', 'Audio recording made during a ceremony.', 'Recorded by J. Harris', 1962, FALSE, 'Sound recording', 'item003.jpg'),
    (4, 4, 2, 'Hand drawn map of waterholes', 'Map showing waterholes and travel routes.', 'Unknown', 1951, TRUE, 'Map', 'item004.jpg'),
    (5, 2, 1, 'Photograph, family group', 'Black and white photograph of a family group.', 'Unknown photographer', 1948, FALSE, 'Photograph', 'item005.jpg'),
    (6, 7, 1, 'Carved wooden shield', 'Shield carved from a single piece of wood.', 'Unknown maker', 1920, TRUE, 'Physical object', 'item006.jpg'),
    (7, 6, 2, 'Language word list', 'Handwritten list of words with English meanings.', 'Unknown', 1975, FALSE, 'Manuscript', 'item007.jpg'),
    (8, 8, 3, 'Oral history interview', 'Interview about family history and Country.', 'Interviewed by L. Grant', 1988, FALSE, 'Sound recording', 'item008.jpg'),
    (9, 9, 1, 'Letter to the mission superintendent', 'Letter asking for the return of personal belongings.', 'Unknown', 1939, FALSE, 'Letter', 'item009.jpg'),
    (10, 2, 1, 'Photograph, cattle station workers', 'Photograph of stockmen at a cattle station.', 'Unknown photographer', 1955, FALSE, 'Photograph', 'item010.jpg');

-- ---------------------------------------------------------------------
-- Junction tables
-- ---------------------------------------------------------------------

INSERT INTO UserRole (userID, roleID)
VALUES
    (1, 1),
    (2, 3),
    (3, 3), 
    (3, 2),
    (4, 2),
    (5, 2),
    (6, 2),
    (7, 2),
    (8, 2),
    (9, 2),
    (10, 2),
    (11, 1),
    (12, 1),
    (13, 1),
    (14, 4),
    (15, 4);


INSERT INTO UserCommunity (communityID, userID)
VALUES
    (1, 4),
    (1, 5),
    (2, 5),
    (3, 6),
    (4, 7),
    (5, 8),
    (6, 8),
    (6, 9),
    (7, 10),
    (8, 4),
    (9, 3);

INSERT INTO ItemCommunity (itemID, communityID, relationshipType, traditionalName, communityDescription)
VALUES
    (1, 1, 'Custodian', '[Traditional name]', '[Community A''s account of the basket]'),
    (1, 2, 'Associated', NULL, '[Community B''s account of the basket]'),
    (2, 3, 'Custodian', '[Traditional name]', '[Community C''s account of the recording]'),
    (3, 4, 'Custodian', NULL, NULL),
    (4, 5, 'Custodian', '[Traditional name]', '[Community E''s account of the map]'),
    (5, 5, 'Custodian', NULL, '[Community E''s account of the photograph]'),
    (5, 6, 'Associated', NULL, NULL),
    (6, 2, 'Custodian', NULL, NULL),
    (7, 7, 'Custodian', '[Traditional name]', '[Community G''s account of the word list]'),
    (8, 1, 'Custodian', NULL, NULL);

INSERT INTO ItemCulturalProtocol (itemID, protocolID)
VALUES
    (1, 1),
    (3, 2),
    (3, 5),
    (4, 6),
    (5, 1),
    (6, 8),
    (7, 7),
    (8, 3),
    (8, 5),
    (9, 10);

-- ---------------------------------------------------------------------
-- History tables
-- ---------------------------------------------------------------------

INSERT INTO AccessDecision (decisionID, itemID, userID, communityID, outcomeStatusID, date, notes)
VALUES
    (1, 1, 4, 1, 2, '2026-03-02 10:15:00', 'Approved for display.'),
    (2, 1, 5, 2, 3, '2026-03-10 14:30:00', 'Shows a relative who has passed. Family to be consulted first.'),
    (3, 1, 5, 2, 2, '2026-06-01 09:00:00', 'Family consent given.'),
    (4, 2, 6, 3, 2, '2026-03-15 11:00:00', 'Happy for this to be shared.'),
    (5, 3, 7, 4, 3, '2026-04-02 16:45:00', 'Secret or sacred. Not for public display.'),
    (6, 4, 8, 5, 2, '2026-04-20 10:30:00', 'Approved, but not for commercial use.'),
    (7, 5, 8, 5, 2, '2026-05-05 13:20:00', 'Approved by Community E.'),
    (8, 6, 5, 2, 1, '2026-05-12 15:00:00', 'Need more time to find out where this came from.'),
    (9, 7, 10, 7, 2, '2026-06-10 09:45:00', 'Approved. Please credit the community.'),
    (10, 8, 4, 1, 3, '2026-06-18 14:10:00', 'Community use only. Women''s knowledge.');

INSERT INTO Comment (commentID, userID, communityID, itemID, body, postedAt)
VALUES
    (1, 2, NULL, 1, 'This item is linked to Communities A and B. Please share any questions here before recording your decision.', '2026-02-28 09:00:00'),
    (2, 4, 1, 1, 'We''re happy for the basket to be shown. We''d like our name for it included on the page.', '2026-03-02 10:05:00'),
    (3, 5, 2, 1, 'The photograph shows a relative who has passed. We need to speak with family first.', '2026-03-05 16:20:00'),
    (4, 7, 4, 3, 'This recording must not be shown publicly.', '2026-04-01 17:45:00'),
    (5, 3, NULL, 6, 'Let us know if you need more information about where this came from.', '2026-05-13 10:30:00'),
    (6, 5, 2, 6, 'Thanks. We''d like to know who collected it.', '2026-05-14 13:00:00'),
    (7, 2, NULL, 5, 'Community F, this item is waiting on your review.', '2026-05-20 11:00:00'),
    (8, 9, 6, 5, 'We''ll discuss this at our next meeting.', '2026-05-22 15:10:00'),
    (9, 5, 2, 1, 'Family have agreed. We''ll record our decision today.', '2026-06-01 08:45:00'),
    (10, 3, NULL, 9, 'No community is linked to this item yet. We''re researching where it came from.', '2026-06-25 09:30:00');

INSERT INTO AccessRequest (requestID, itemID, userID, requestedAt, statement)
VALUES
    (1,  3,  14, '2026-07-02 09:30:00', 'I''m researching songs from the river valley for my family history and would like to hear this recording.'),
    (2,  5,  15, '2026-07-19 11:20:00', 'The family group may include my grandmother. I''d like to view the photograph to confirm.'),
    (3,  8,  14, '2026-08-03 10:15:00', 'My mother''s family is from this area, and I would like to hear the interview as part of reconnecting with them.'),
    (4,  6,  6,  '2026-08-12 13:40:00', 'This shield may come from our Country. Our Elders would like to compare it with objects held by our community.'),
    (5,  9,  15, '2026-09-01 08:50:00', 'I''m researching mission records and would like to read this letter.'),
    (6,  5,  14, '2026-09-08 16:05:00', 'I''d like to use this photograph in a published book about the region.'),
    (7,  6,  15, '2026-10-05 09:00:00', 'I''m a woodworker and would like to study how the shield was carved.'),
    (8,  8,  15, '2026-10-21 12:00:00', 'I''d like to hear the interview for a university research project on family histories.'),
    (9,  10, 14, '2026-11-20 10:10:00', 'My great-grandfather worked as a stockman and may be in this photograph.'),
    (10, 3,  9,  '2026-11-28 13:30:00', 'Our community may share songs with Community D. I''d like to hear the recording to compare.');

INSERT INTO RequestDecision (requestDecisionID, requestID, communityID, userID, outcomeID, decidedAt, notes, expiresAt)
VALUES
    (1,  1,  4, 7, 3, '2026-07-09 14:00:00', 'Secret or sacred. This recording is not available outside the community.', NULL),
    (2,  2,  5, 8, 2, '2026-07-24 10:00:00', 'Approved for viewing in the library reading room.', '2027-01-31 23:59:59'),
    (3,  2,  6, 9, 2, '2026-07-28 15:30:00', 'Approved. Family members may view it.', '2027-01-31 23:59:59'),
    (4,  3,  1, 4, 2, '2026-08-20 11:00:00', 'Approved after speaking with the women''s group. In-library viewing only.', '2027-02-28 23:59:59'),
    (5,  4,  2, 5, 2, '2026-08-18 09:15:00', 'Approved for comparison until the end of October.', '2026-10-31 23:59:59'),
    (6,  6,  5, 8, 2, '2026-09-15 10:30:00', 'Happy for it to be viewed, but publication needs separate approval.', '2027-03-31 23:59:59'),
    (7,  6,  6, 9, 3, '2026-09-22 14:45:00', 'Not to be published. The photograph shows people who have passed.', NULL),
    (8,  7,  2, 5, 2, '2026-10-09 10:00:00', 'Approved for study.', '2027-04-30 23:59:59'),
    (9,  7,  2, 5, 3, '2026-11-02 15:20:00', 'Approval withdrawn. The family has asked that the shield not be viewed until its origin is confirmed.', NULL),
    (10, 10, 4, 7, 1, '2026-12-03 11:45:00', 'Need to consult with senior Elders before deciding.', NULL);

COMMIT;
-- Additional synthetic records for meaningful search/filter/pagination demonstrations.
START TRANSACTION;
INSERT INTO Item (itemID,collectionID,statusID,title,description,creator,year,circa,format,image) VALUES
(11,1,2,'Fictional field archive example 01','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2000,0,'Sound recording',NULL),
(12,1,2,'Fictional field archive example 02','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2002,0,'Manuscript',NULL),
(13,1,2,'Fictional field archive example 03','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2004,0,'Programme',NULL),
(14,1,2,'Fictional field archive example 04','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2006,0,'Sound recording',NULL),
(15,1,2,'Fictional field archive example 05','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2008,0,'Manuscript',NULL),
(16,1,2,'Fictional field archive example 06','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2010,0,'Programme',NULL),
(17,1,2,'Fictional field archive example 07','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2012,0,'Sound recording',NULL),
(18,1,2,'Fictional field archive example 08','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2014,0,'Manuscript',NULL),
(19,1,2,'Fictional field archive example 09','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2016,0,'Programme',NULL),
(20,1,2,'Fictional field archive example 10','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2018,0,'Sound recording',NULL),
(21,1,2,'Fictional field archive example 11','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2020,0,'Manuscript',NULL),
(22,1,2,'Fictional field archive example 12','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2022,0,'Programme',NULL),
(23,6,2,'Fictional learning resource 13','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2024,0,'Sound recording',NULL),
(24,6,2,'Fictional learning resource 14','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2026,0,'Manuscript',NULL),
(25,10,2,'Fictional learning resource 15','Synthetic library demonstration record for testing search and filters; not a reproduction of Indigenous cultural material.','Fictional library education team',2028,0,'Programme',NULL);
INSERT INTO ItemCommunity (itemID,communityID,relationshipType,traditionalName,communityDescription) VALUES
(11,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(12,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(13,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(14,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(15,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(16,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(17,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(18,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(19,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(20,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(21,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(22,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(23,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(24,4,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.'),
(25,3,'Demonstration association',NULL,'Fictional sample association for software testing; community guidance has not been represented.');
INSERT INTO AccessDecision (itemID,userID,communityID,outcomeStatusID,date,notes) VALUES
(11,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(12,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(13,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(14,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(15,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(16,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(17,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(18,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(19,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(20,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(21,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(22,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(23,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(24,7,4,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.'),
(25,6,3,2,'2026-12-01 09:00:00','Fictional demonstration record approved for testing only.');
COMMIT;
