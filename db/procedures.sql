USE tricount; 

DELIMITER // 
CREATE OR REPLACE PROCEDURE p_i_users(uN VARCHAR(255), ema VARCHAR(255), pssw VARCHAR(255))
BEGIN 
    INSERT INTO user (userName, email, password) VALUES (uN, ema, pssw); 
END // 
DELIMITER ; 

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_trips(tn VARCHAR(255), oId INT, curr VARCHAR(10), sD DATE, eD DATE)
BEGIN 
    INSERT INTO trip (tripName, creatorId, currency, startDate, endDate) VALUES (tn, oId, curr, sD, eD); 
END // 
DELIMITER ; 

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_trip_members(uId INT, tId INT)
BEGIN
    INSERT INTO trip_member (userId, tripId) VALUES (uId, tId); 
END  //
DELIMITER ; 

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_payments(uId INT, tId INT, cId INT, am DECIMAL(12,2), nam VARCHAR(255), des TEXT DEFAULT NULL)
BEGIN 
    INSERT INTO payment (paidBy, tripId, createdBy, amount, name, description) VALUES (uId, tId, cId, am, nam, des); 
END // 
DELIMITER ; 
