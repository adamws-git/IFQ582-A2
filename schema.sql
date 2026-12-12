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


