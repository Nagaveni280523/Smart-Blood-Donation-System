import mysql.connector

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="PasswordforMySQL@05",
        database="bloodcare"
    )

def add_blood_request(patient_name, blood_group, units_required,
                      hospital, phone, urgency):

    print("DATA RECEIVED:")
    print(patient_name, blood_group, units_required,
          hospital, phone, urgency)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO blood_requests
    (patient_name, blood_group, units_required,
     hospital, phone, urgency)
    VALUES (%s,%s,%s,%s,%s,%s)
    """,
    (patient_name, blood_group, units_required,
     hospital, phone, urgency))

    print("INSERT EXECUTED")

    conn.commit()

    print("COMMIT DONE")

    conn.close()


def add_donation_history(donor_id, donation_date,
                         hospital, units_donated):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO donation_history
    (donor_id, donation_date,
     hospital, units_donated)
    VALUES (%s,%s,%s,%s)
    """,
    (donor_id, donation_date,
     hospital, units_donated))

    conn.commit()
    conn.close()


def add_certificate(donor_id, certificate_date):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO certificates
    (donor_id, certificate_date,
     certificate_status)
    VALUES (%s,%s,%s)
    """,
    (donor_id, certificate_date, "Generated"))

    conn.commit()
    conn.close()


def add_hospital(hospital_name,
                 city,
                 address,
                 contact_person,
                 phone):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO hospitals
    (hospital_name, city,
     address, contact_person,
     phone)
    VALUES (%s,%s,%s,%s,%s)
    """,
    (hospital_name, city,
     address, contact_person,
     phone))

    conn.commit()
    conn.close()


def add_alert(blood_group,
              location,
              message,
              status):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO emergency_alerts
    (blood_group, location,
     message, status)
    VALUES (%s,%s,%s,%s)
    """,
    (blood_group, location,
     message, status))

    conn.commit()
    conn.close()


def add_certificate(donor_id,
                    certificate_date,
                    certificate_status):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO certificates
    (donor_id,
     certificate_date,
     certificate_status)

    VALUES (%s,%s,%s)
    """,
    (donor_id,
     certificate_date,
     certificate_status))

    conn.commit()
    conn.close()