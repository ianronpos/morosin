USE tricount; 

SET FOREIGN_KEY_CHECKS=0;

TRUNCATE TABLE users; 
TRUNCATE TABLE trips; 
TRUNCATE TABLE trip_members; 
TRUNCATE TABLE payments; 
TRUNCATE TABLE payment_splits;  

SET FOREIGN_KEY_CHECKS=1;

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_all_users()
BEGIN 
    CALL p_i_users('Ian', 'ian.ronco2006@gmail.com', '9841'); 
    CALL p_i_users('Amanda', 'amygonzalez@gmail.com', 'amanda'); 
    CALL p_i_users('Kan', 'kanghao@gmail.com', 'kan'); 
    CALL p_i_users('Elena', 'elenapd06@gmail.com', 'elenaPerez'); 
    CALL p_i_users('Izel', 'izelsc@gmail.com', 'izel'); 
    CALL p_i_users('Irene', 'irene@gmail.com', 'Irene'); 
    CALL p_i_users('Laura', 'laura@gmail.com', 'laura'); 
    CALL p_i_users('Martin', 'martin@gmail.com', 'martin'); 
    CALL p_i_users('Javi', 'Javi@gmail.com', 'Javi');
    CALL p_i_users('Jaime', 'jaime@gmail.com', 'jaime'); 
END // 
DELIMITER ;


DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_all_trips()
BEGIN
    CALL p_i_trips('Tenerife 3', 1, 'EUR', '2025-07-15', '2025-07-24');
    CALL p_i_trips('Bilbao', 5, 'EUR', '2026-07-16', '2026-07-20');  
    CALL p_i_trips('Sevilla 1', 1, 'EUR', '2027-01-28', NULL); 
END // 
DELIMITER ; 

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_all_trip_members()
BEGIN 
    CALL p_i_trip_members(1,2);
    CALL p_i_trip_members(2,2);
    CALL p_i_trip_members(3,2);
    CALL p_i_trip_members(4,2);
    CALL p_i_trip_members(5,2);
    CALL p_i_trip_members(6,2);
    CALL p_i_trip_members(7,2);
    CALL p_i_trip_members(8,2);
    CALL p_i_trip_members(9,2);
    CALL p_i_trip_members(10,2);

    CALL p_i_trip_members(1,3); 
    CALL p_i_trip_members(9,3);
    CALL p_i_trip_members(10,3);  
END // 
DELIMITER ; 

DELIMITER //
CREATE OR REPLACE PROCEDURE p_i_all_payments()
BEGIN 
    CALL p_i_payments(1, 2, 1, 50, 'Entradas museo', 'Compra de todas las entradas para el museo maritimo de Bilbao el dia 3 a las 11:20'); 
    CALL p_i_payments(4, 2, 3, 200.15, 'Comida en bar'); 
    CALL p_i_payments(8, 2, 1, 75.50, 'Barik', 'Recarga bono GG bilbao'); 
    CALL p_i_payments(10, 2, 4, 15, 'Desayuno martes'); 
END //
DELIMITER ; 

CALL p_i_all_users();

CALL p_i_all_trips(); 

CALL p_i_all_trip_members(); 

CALL p_i_all_payments(); 

