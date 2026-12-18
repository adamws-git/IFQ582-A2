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
    (10, 2, 1, 'Photograph, cattle station workers', 'Photograph of stockmen at a cattle station.', 'Unknown photographer', 1955, FALSE, 'Photograph', 'item010.jpg'),
    (11, 5, 2, 'Mission school teacher''s diary', 'Daily diary kept by a teacher at the mission school.', 'Unknown', 1931, FALSE, 'Manuscript', 'item011.jpg'),
    (12, 3, 3, 'Fibre dilly bag', 'Small carry bag woven from plant fibre.', 'Unknown maker', 1940, TRUE, 'Physical object', 'item012.jpg'),
    (13, 10, 1, 'Language picture cards', 'Set of picture cards for teaching words to children.', 'Produced with Community J', 1994, FALSE, 'Printed material', 'item013.jpg'),
    (14, 8, 2, 'Oral history, droving days', 'Interview about droving cattle along the stock routes.', 'Interviewed by L. Grant', 1991, FALSE, 'Sound recording', 'item014.jpg'),
    (15, 7, 3, 'Ground stone axe head', 'Stone axe head ground to a sharp edge.', 'Unknown maker', 1900, TRUE, 'Physical object', 'item015.jpg');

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
    (8, 1, 'Custodian', NULL, NULL),
    (11, 8, 'Custodian', '[Traditional name]', '[Community H''s account of the diary]'),
    (11, 9, 'Associated', NULL, NULL),
    (12, 6, 'Custodian', '[Traditional name]', '[Community F''s account of the bag]'),
    (12, 7, 'Associated', NULL, '[Community G''s account of the bag]'),
    (13, 10, 'Custodian', '[Traditional name]', '[Community J''s account of the cards]'),
    (13, 3, 'Associated', NULL, NULL),
    (14, 4, 'Custodian', NULL, '[Community D''s account of the interview]'),
    (15, 2, 'Custodian', NULL, NULL),
    (15, 5, 'Associated', NULL, '[Community E''s account of the axe head]');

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
    (9, 10),
    (11, 1),
    (11, 7),
    (12, 3),
    (12, 5),
    (13, 7),
    (13, 10),
    (14, 1),
    (14, 6),
    (15, 5);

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
    (10, 8, 4, 1, 3, '2026-06-18 14:10:00', 'Community use only. Women''s knowledge.'),
    (11, 11, 4, 8, 2, '2026-07-06 10:00:00', 'Approved. Please include our name for the diary.'),
    (12, 11, 3, 9, 2, '2026-07-14 13:30:00', 'Approved for display.'),
    (13, 12, 10, 7, 2, '2026-08-04 09:20:00', 'Happy for this to be shown.'),
    (14, 12, 9, 6, 3, '2026-08-11 15:00:00', 'Women''s object. Not for public display.'),
    (15, 13, 6, 3, 2, '2026-09-03 11:10:00', 'Approved for teaching use.'),
    (16, 13, 1, 10, 1, '2026-09-17 14:25:00', 'Recorded on behalf of a Community J Elder after a phone call. They want to check the spellings before deciding.'),
    (17, 14, 7, 4, 2, '2026-10-01 10:40:00', 'Approved, but not for commercial use.'),
    (18, 15, 8, 5, 2, '2026-10-14 09:05:00', 'Approved by Community E.'),
    (19, 15, 5, 2, 3, '2026-10-20 16:30:00', 'Not to be shown until our Elders know how it left Country.');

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
    (10, 3, NULL, 9, 'No community is linked to this item yet. We''re researching where it came from.', '2026-06-25 09:30:00'),
    (11, 2, NULL, 12, 'This item is linked to Communities F and G. Please share any questions here before recording your decision.', '2026-07-30 09:00:00'),
    (12, 9, 6, 12, 'This bag belongs to the women. We''ll record our decision once we have spoken with them.', '2026-08-06 14:15:00'),
    (13, 6, 3, 13, 'Some of the words on these cards are spelt differently in our community.', '2026-09-02 16:40:00'),
    (14, 1, NULL, 13, 'Community J doesn''t have an Elder account yet. I''ll record their decision after speaking with them by phone.', '2026-09-10 10:00:00'),
    (15, 5, 2, 15, 'We''d like to know who collected this axe head and when.', '2026-10-18 11:30:00');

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
    (10, 3,  9,  '2026-11-28 13:30:00', 'Our community may share songs with Community D. I''d like to hear the recording to compare.'),
    (11, 12, 14, '2026-09-05 10:30:00', 'I''m a weaver and would like to see how this bag was made.'),
    (12, 15, 15, '2026-11-03 14:00:00', 'I''m writing a thesis on stone tools and would like to examine this axe head.'),
    (13, 15, 6,  '2026-11-10 09:15:00', 'Our community may have made axes like this one. Our Elders would like to compare it.'),
    (14, 13, 14, '2026-12-01 13:45:00', 'I teach at a local school and would like to use these cards in class.');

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
    (10, 10, 4, 7, 1, '2026-12-03 11:45:00', 'Need to consult with senior Elders before deciding.', NULL),
    (11, 11, 6, 9, 3, '2026-09-12 11:00:00', 'This bag is for women of the community only.', NULL),
    (12, 11, 7, 10, 2, '2026-09-14 10:00:00', 'Fine with us, if Community F agrees.', '2027-03-31 23:59:59'),
    (13, 12, 5, 8, 2, '2026-11-08 09:30:00', 'Approved for study in the library reading room.', '2027-05-31 23:59:59'),
    (14, 12, 2, 5, 1, '2026-11-12 15:00:00', 'Waiting until we know how it left Country.', NULL),
    (15, 13, 2, 5, 2, '2026-11-17 10:20:00', 'Approved. We''re happy to compare it with Community C.', NULL),
    (16, 13, 5, 8, 2, '2026-11-19 13:00:00', 'Approved.', '2027-02-28 23:59:59');

COMMIT;
