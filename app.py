from flask import Flask, render_template, request
import mysql.connector
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

# MYSQL CONNECTION
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="NCR@06022010",
    database="booking_system"
)

cursor = db.cursor(buffered=True)

# UPLOAD FOLDER
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# HOME
@app.route('/')
def home():
    return render_template('index.html')


# BOOK
@app.route('/book', methods=['GET', 'POST'])
def book():

    if request.method == 'POST':

        # FORM DATA
        specification = request.form['specification']
        pant_name = request.form['pant_name']
        specification2 = request.form.get('specification2', '')
        size = request.form.get('size', '')
        delivery_date = request.form['delivery_date']
        return_date = request.form['return_date']

        # IMAGE
        image = request.files['image']

        # ==============================
        # CHECK PANT BOOKING
        # ==============================

        cursor.execute(
            """
            SELECT * FROM bookings
            WHERE pant_name = %s
            AND (
                (%s BETWEEN delivery_date AND return_date)
                OR
                (%s BETWEEN delivery_date AND return_date)
                OR
                (delivery_date BETWEEN %s AND %s)
            )
            """,
            (
                pant_name,
                delivery_date,
                return_date,
                delivery_date,
                return_date
            )
        )

        pant_booked = cursor.fetchall()

        # ==============================
        # CHECK PIECE BOOKING
        # ==============================

        cursor.execute(
            """
            SELECT * FROM bookings
            WHERE specification = %s
            AND (
                (%s BETWEEN delivery_date AND return_date)
                OR
                (%s BETWEEN delivery_date AND return_date)
                OR
                (delivery_date BETWEEN %s AND %s)
            )
            """,
            (
                specification,
                delivery_date,
                return_date,
                delivery_date,
                return_date
            )
        )

        piece_booked = cursor.fetchall()

        # ==============================
        # MESSAGE LOGIC
        # ==============================

        if pant_booked and piece_booked:
            message = "Pant and Piece both are already booked"

        elif pant_booked:
            message = "This Pant is already booked"

        elif piece_booked:
            message = "This Piece is already booked"

        else:
            message = None

        # ==============================
        # SHOW BOOKED GUI
        # ==============================

        if message:

            return f"""
            <!DOCTYPE html>
            <html>

            <head>

                <title>Already Booked</title>

                <style>

                    *{{
                        margin:0;
                        padding:0;
                        box-sizing:border-box;
                        font-family:Arial;
                    }}

                    body{{
                        height:100vh;
                        display:flex;
                        justify-content:center;
                        align-items:center;
                        background:linear-gradient(135deg,#141e30,#243b55);
                    }}

                    .box{{
                        width:500px;
                        padding:45px;
                        border-radius:30px;

                        background:rgba(255,255,255,0.1);
                        backdrop-filter:blur(15px);

                        box-shadow:0 10px 40px rgba(0,0,0,0.4);

                        text-align:center;
                        color:white;
                    }}

                    h1{{
                        font-size:36px;
                        margin-bottom:25px;
                        color:#ff4d4d;
                    }}

                    p{{
                        font-size:22px;
                        margin-bottom:35px;
                        line-height:1.6;
                    }}

                    button{{
                        padding:15px 35px;
                        border:none;
                        border-radius:15px;

                        background:linear-gradient(135deg,#00c6ff,#0072ff);

                        color:white;
                        font-size:18px;
                        cursor:pointer;
                    }}

                    button:hover{{
                        transform:scale(1.05);
                    }}

                </style>

            </head>

            <body>

                <div class="box">

                    <h1>BOOKING NOT AVAILABLE</h1>

                    <p>{message}</p>

                    <a href="/">
                        <button>Back to Dashboard</button>
                    </a>

                </div>

            </body>

            </html>
            """

        # ==============================
        # SAVE IMAGE
        # ==============================

        db_image_path = ""

        if image.filename != "":

            original_filename = secure_filename(image.filename)

            unique_filename = str(uuid.uuid4()) + "_" + original_filename

            image_path = os.path.join(
                UPLOAD_FOLDER,
                unique_filename
            )

            image.save(image_path)

            db_image_path = "uploads/" + unique_filename

        # ==============================
        # INSERT BOOKING
        # ==============================

        cursor.execute(
            """
            INSERT INTO bookings
            (
                image_path,
                specification,
                pant_name,
                specification2,
                size,
                delivery_date,
                return_date
            )

            VALUES (%s, %s, %s, %s, %s,%s,%s)
            """,
            (
                db_image_path,
                specification,
                pant_name,
                specification2,
                size,
                delivery_date,
                return_date
            )
        )

        db.commit()

        # ==============================
        # SUCCESS GUI
        # ==============================

        return """
        <!DOCTYPE html>
        <html>

        <head>

            <title>Booking Successful</title>

            <style>

                *{
                    margin:0;
                    padding:0;
                    box-sizing:border-box;
                    font-family:Arial;
                }

                body{
                    height:100vh;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                    background:linear-gradient(135deg,#141e30,#243b55);
                }

                .box{
                    width:500px;
                    padding:45px;
                    border-radius:30px;

                    background:rgba(255,255,255,0.1);
                    backdrop-filter:blur(15px);

                    box-shadow:0 10px 40px rgba(0,0,0,0.4);

                    text-align:center;
                    color:white;
                }

                h1{
                    font-size:38px;
                    margin-bottom:25px;
                    color:#00ff99;
                }

                p{
                    font-size:22px;
                    margin-bottom:35px;
                }

                button{
                    padding:15px 35px;
                    border:none;
                    border-radius:15px;

                    background:linear-gradient(135deg,#00c6ff,#0072ff);

                    color:white;
                    font-size:18px;
                    cursor:pointer;
                }

                button:hover{
                    transform:scale(1.05);
                }

            </style>

        </head>

        <body>

            <div class="box">

                <h1>BOOKING SUCCESSFUL</h1>

                <p>Your item has been booked successfully.</p>

                <a href="/">
                    <button>Back to Dashboard</button>
                </a>

            </div>

        </body>

        </html>
        """

    return render_template('book.html')


# SEARCH
@app.route('/search', methods=['GET', 'POST'])
def search():

    result = None
    status = ""

    if request.method == 'POST':

        specification = request.form['specification']
        pant_name = request.form['pant_name']
        search_date = request.form['search_date']

        query = """
        SELECT * FROM bookings
        WHERE %s BETWEEN delivery_date AND return_date
        """

        values = [search_date]

        if specification:
            query += " AND specification LIKE %s"
            values.append("%" + specification + "%")

        if pant_name:
            query += " AND pant_name LIKE %s"
            values.append("%" + pant_name + "%")

        cursor.execute(query, tuple(values))

        result = cursor.fetchall()

        if result:
            status = "BOOKED"
        else:
            status = "AVAILABLE"

    return render_template(
        'search.html',
        result=result,
        status=status
    )


# DELIVERY
@app.route('/delivery', methods=['GET', 'POST'])
def delivery():

    result = None

    if request.method == 'POST':

        delivery_date = request.form['delivery_date']

        cursor.execute(
            """
            SELECT * FROM bookings
            WHERE delivery_date = %s
            """,
            (delivery_date,)
        )

        result = cursor.fetchall()

    return render_template(
        'delivery.html',
        result=result
    )


# RETURN
@app.route('/return', methods=['GET', 'POST'])
def return_page():

    result = None

    if request.method == 'POST':

        return_date = request.form['return_date']

        cursor.execute(
            """
            SELECT * FROM bookings
            WHERE return_date = %s
            """,
            (return_date,)
        )

        result = cursor.fetchall()
    return render_template(
        'return.html',
        result=result
    )
# ALL BOOKINGS
@app.route('/all_bookings')
def all_bookings():

    cursor.execute(
        """
        SELECT * FROM bookings
        ORDER BY id DESC
        """
    )

    result = cursor.fetchall()

    return render_template(
        'all_bookings.html',
        result=result
    )
    
# EDIT BOOKING
@app.route('/edit_booking/<int:id>', methods=['GET', 'POST'])
def edit_booking(id):

    # =========================
    # UPDATE DATA
    # =========================

    if request.method == 'POST':

        specification = request.form['specification']
        pant_name = request.form['pant_name']
        specification2 = request.form.get('specification2', '')
        size = request.form.get('size', '')
        delivery_date = request.form['delivery_date']
        return_date = request.form['return_date']

        cursor.execute(
            """
            UPDATE bookings
            SET
                specification = %s,
                pant_name = %s,
                specification2 = %s,
                size = %s,
                delivery_date = %s,
                return_date = %s
            WHERE id = %s
            """,
            
            (
                specification,
                pant_name,
                specification2,
                size,
                delivery_date,
                return_date,
                id
            )
        )

        db.commit()

        return """
        <!DOCTYPE html>
        <html>

        <head>

            <title>Updated</title>

            <style>

                *{
                    margin:0;
                    padding:0;
                    box-sizing:border-box;
                    font-family:Arial;
                }

                body{
                    height:100vh;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                    background:linear-gradient(135deg,#141e30,#243b55);
                }

                .box{
                    width:500px;
                    padding:45px;
                    border-radius:30px;
                    background:rgba(255,255,255,0.1);
                    backdrop-filter:blur(15px);
                    box-shadow:0 10px 40px rgba(0,0,0,0.4);
                    text-align:center;
                    color:white;
                }

                h1{
                    font-size:38px;
                    margin-bottom:25px;
                    color:#00ff99;
                }

                p{
                    font-size:22px;
                    margin-bottom:35px;
                }

                button{
                    padding:15px 35px;
                    border:none;
                    border-radius:15px;
                    background:linear-gradient(135deg,#00c6ff,#0072ff);
                    color:white;
                    font-size:18px;
                    cursor:pointer;
                }

            </style>

        </head>

        <body>

            <div class="box">

                <h1>UPDATED</h1>

                <p>Booking updated successfully.</p>

                <a href="/all_bookings">
                    <button>Back to All Bookings</button>
                </a>

            </div>

        </body>

        </html>
        """

    # =========================
    # GET CURRENT DATA
    # =========================

    cursor.execute(
        """
        SELECT * FROM bookings
        WHERE id = %s
        """,
        (id,)
    )

    booking = cursor.fetchone()

    return render_template(
        'edit_booking.html',
        booking=booking
    )
# DELETE BOOKING
@app.route('/delete_booking/<int:id>')
def delete_booking(id):

    # GET IMAGE PATH
    cursor.execute(
        """
        SELECT image_path FROM bookings
        WHERE id = %s
        """,
        (id,)
    )

    image = cursor.fetchone()

    # DELETE IMAGE FILE
    if image and image[0]:

        image_path = os.path.join(
            "static",
            image[0]
        )

        if os.path.exists(image_path):
            os.remove(image_path)

    # DELETE DATABASE ENTRY
    cursor.execute(
        """
        DELETE FROM bookings
        WHERE id = %s
        """,
        (id,)
    )

    db.commit()

    return """
    <!DOCTYPE html>
    <html>

    <head>

        <title>Deleted</title>

        <style>

            *{
                margin:0;
                padding:0;
                box-sizing:border-box;
                font-family:Arial;
            }

            body{
                height:100vh;
                display:flex;
                justify-content:center;
                align-items:center;
                background:linear-gradient(135deg,#141e30,#243b55);
            }

            .box{
                width:500px;
                padding:45px;
                border-radius:30px;
                background:rgba(255,255,255,0.1);
                backdrop-filter:blur(15px);
                box-shadow:0 10px 40px rgba(0,0,0,0.4);
                text-align:center;
                color:white;
            }

            h1{
                font-size:38px;
                margin-bottom:25px;
                color:#ff4d4d;
            }

            p{
                font-size:22px;
                margin-bottom:35px;
            }

            button{
                padding:15px 35px;
                border:none;
                border-radius:15px;
                background:linear-gradient(135deg,#00c6ff,#0072ff);
                color:white;
                font-size:18px;
                cursor:pointer;
            }

        </style>

    </head>

    <body>

        <div class="box">

            <h1>DELETED</h1>

            <p>Booking deleted successfully.</p>

            <a href="/all_bookings">
                <button>Back to All Bookings</button>
            </a>

        </div>

    </body>

    </html>
    """
@app.route('/confirm_delete/<int:id>')
def confirm_delete(id):

    return f"""
    <!DOCTYPE html>
    <html>

    <head>

        <title>Confirm Delete</title>

        <style>

            body{{
                height:100vh;
                display:flex;
                justify-content:center;
                align-items:center;
                background:linear-gradient(135deg,#141e30,#243b55);
                font-family:Arial;
            }}

            .box{{
                width:500px;
                padding:40px;
                text-align:center;
                border-radius:25px;
                background:rgba(255,255,255,0.1);
                backdrop-filter:blur(15px);
                color:white;
            }}

            .btn{{
                padding:12px 30px;
                border:none;
                border-radius:12px;
                color:white;
                cursor:pointer;
                margin:10px;
                text-decoration:none;
                display:inline-block;
            }}

            .yes{{
                background:#ef4444;
            }}

            .no{{
                background:#22c55e;
            }}

        </style>

    </head>

    <body>

        <div class="box">

            <h1>Delete Booking?</h1>

            <p>Are you sure you want to delete this booking?</p>

            <a class="btn yes" href="/delete_booking/{id}">
                Yes
            </a>

            <a class="btn no" href="/all_bookings">
                No
            </a>

        </div>

    </body>

    </html>s
    """


# RUN APP
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)