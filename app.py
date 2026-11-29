from flask import Flask,render_template,request,redirect,url_for,session

from db_config import get_database_connection


# Create Flask Application
app=Flask(__name__)

app.secret_key = 'student_task_manager'

# Login page

# Route for the login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        #Create database connection
        connection = get_database_connection()
        
        #Create cursor object
        cursor = connection.cursor(dictionary=True)

        query="""
            SELECT * FROM users
            WHERE username = %s AND password = %s
        """

        cursor.execute(query,(username,password))

        user = cursor.fetchone()

        cursor.close()

        connection.close()
        # Check if user is authentication

        if user:

            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            # if user present in session redirect to the dashboard
            return redirect('/')
        
        else:

            return render_template(
                'login.html',
                error='Invalid Username or Password'
            )
    
    return render_template(
        "login.html",
        error=None
    )

# Logout Route
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# Dashboard page(home page)
@app.route("/")
def home():

    # Check user Login
    if 'user_id' not in session:

        return redirect('/login')
    

    #Create database connection
    connection = get_database_connection()

    #Create cursor object
    cursor = connection.cursor()

    # Total Student records

    query = """
        SELECT COUNT(*) FROM students
     """
    #Execute Query
    cursor.execute(query)

    #Fetch count
    total_students = cursor.fetchone()[0]

    # Total Tasks Record
    
    query = """
            SELECT COUNT(*) FROM tasks
         """
    #Execute Query
    cursor.execute(query)
    
    #Fetch count
    total_tasks = cursor.fetchone()[0]

# Total attendance record

    query = """
        SELECT COUNT(*) FROM attendance
     """
    #Execute Query
    cursor.execute(query)

     #Fetch count
    total_attendance = cursor.fetchone()[0]

# Total Student_tasks

    query = """
        SELECT COUNT(*) FROM student_tasks
     """
    #Execute Query
    cursor.execute(query)
    #Fetch count
    total_assignments = cursor.fetchone()[0]

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks = total_tasks,
        total_attendance = total_attendance,
        total_assignments = total_assignments,
    )


@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')
    # create
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        # Get the form data
        fname = request.form["fname"]
        lname = request.form["lname"]
        gender = request.form["gender"]
        mobile = request.form["mobile"]
        course = request.form["course"]
        email = request.form["email"]

        # SQL query to insert a new student into the database
        query = """INSERT INTO students (first_name, last_name, gender, mobile_number, course_name, email) VALUES (%s, %s, %s, %s, %s, %s)"""
        cursor.execute(query, (fname, lname, gender, mobile, course, email))
        connection.commit()

        #Close Connection
        cursor.close()
        connection.close()

        # Redirect to Students List Page
        return redirect(url_for("student"))

    return render_template("add_student.html")

# student list page
@app.route('/student')
def student():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch all students
    query ="""
        SELECT * FROM students
        ORDER BY student_id DESC
    """
    # Execute Query
    cursor.execute(query)

    # fetch all students
    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    # send data to html page
    return render_template(
        'student.html',
        students=student_list
    )

@app.route('/edit_student/<int:student_id>',methods=['GET','POST'])
def edit_student(student_id):

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    # Create Cursor object
    cursor =  connection.cursor(dictionary=True)

    # Check form submission 
    if request.method == 'POST':

        # GET form data
        fname = request.form['fname']
        lname = request.form["lname"]
        gender = request.form["gender"]
        mobile = request.form["mobile"]
        course = request.form["course"]
        email = request.form["email"]

        # SQL update query
        query ="""
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                course_name = %s,
                email = %s
            WHERE student_id = %s
        """

        cursor.execute(
            query,
            (
                fname,
                lname,
                gender,
                mobile,
                course,
                email,
                student_id
            )
        )

        # save changes
        connection.commit()

        #close connection
        cursor.close()

        connection.close()

        #Redirect to student list
        return redirect(url_for('student'))

    #fetch existing student data 
    query ="""
        SELECT * from students
        WHERE student_id = %s 
    """
    cursor.execute(query,(student_id,))
    # fetch single student
    student = cursor.fetchone()
    
    #close connection 
    cursor.close()

    connection.close()

    # Load edit page
    return render_template(
        'edit_student.html',
        student = student
    )

# Delete Student Route
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL delete query
    query = """
        DELETE from students 
        WHERE student_id = %s 
    """

    cursor.execute(query,(student_id,))

    # save connection
    connection.commit()

    cursor.close()
    connection.close()

    return redirect('/student')

   # Attendence Page

@app.route('/attendence', methods=['GET','POST'])
def attendence():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    # create database connection
    connection = get_database_connection()
    
    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # save attendence details from the attendence form
    if request.method == 'POST':

        # Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remarks']

        # SQL insert query
        query ="""
            INSERT INTO attendance
            (
                student_id,
                attendence_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        # Execute query

        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )

        # save changes 
        connection.commit()

        # redirect to attendance page
        return redirect('/attendence')

    # fetch students
    query ="""
            SELECT * 
            FROM students
            ORDER BY first_name ASC
        """

    cursor.execute(query)

        # fetch student
    student_list = cursor.fetchall()

        #close connection 
    cursor.close()
    connection.close()

        # Load Page
    return render_template(
        'attendance.html',
         students= student_list
    )

@app.route('/attendence_report')  
def attendence_report():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    connection = get_database_connection()


    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
        
            attendance.attendence_id,
            attendance.attendence_date,
            attendance.attendance_status,
            attendance.remarks,   

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance 

        INNER JOIN students
            ON  attendance.student_id = students.student_id

            ORDER BY attendance.attendence_id DESC

        """

    cursor.execute(query)

    # Fetch attendance records 
    attendance_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'attendence_report.html',
        attendences = attendance_list
    )

@app.route('/add_task',methods=['GET','POST'])
def add_task():


    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')
    # save task
    if request.method == 'POST':

        # Get form data
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks =request.form['maximum_marks']

         # create database connection
        connection = get_database_connection()
            
        # create cursor object
        cursor = connection.cursor()

            # SQL INSERT query

        query = """
                INSERT INTO tasks
                (
                    task_name,
                    tsak_description,
                    due_date,
                    maximum_marks
                )
                VALUES(%s,%s,%s,%s)
                """

            # Execute query
        cursor.execute(
                query,
                (
                    task_name,
                    task_description,
                    due_date,
                    maximum_marks
                )
            )

            # Save changes
        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/tasks')

    return render_template('add_task.html')

    # Task list page

@app.route('/tasks')
def tasks():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')
    # create database connection
    connection = get_database_connection()
                
    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query to retrieve all tasks
    query = """
        SELECT * FROM tasks
        ORDER
        BY task_id DESC
        """

    cursor.execute(query)

    # Fetch tasks list

    task_list = cursor.fetchall()

    # close connection
    cursor.close()

    connection.close()

    # Load page
    return render_template(
        'tasks.html',
        tasks = task_list
    )

# Assign Task Page
@app.route('/assign_task',methods=['GET','POST'])
def assign_task():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')
     
    # create database connection
    connection = get_database_connection()
                    
    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # Save Assignment
    if request.method == 'POST':

        # Get form data
        student_id =request.form['student_id']
        task_id =request.form['task_id']
        submission_status =request.form['submission_status']
        marks_obtained =request.form['marks_obtained']
        remarks =request.form['remarks']

        #SQL INSERT query
        query ="""
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date

            )VALUES
            (%s,%s,%s,%s,%s, CURDATE())
        """

        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        # save changes
        connection.commit()

        # Redirect page to the student Tasks report page
        return redirect('/student_tasks')

    # fetch students list
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC 
    """)

    student_list = cursor.fetchall()
    
    # fetch Tasks list
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template('assign_task.html', students=student_list, tasks=task_list)

@app.route('/student_tasks') 
def student_tasks():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login') 
    # create database connection
    connection = get_database_connection()
                           
    # create cursor object
    cursor = connection.cursor(dictionary=True) 

    # SQL Query 
    query ="""
        SELECT 

            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            students.first_name,
            students.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN students
            ON student_tasks.student_id=students.student_id

        INNER JOIN tasks 
            ON student_tasks.task_id = tasks.task_id

        ORDER BY student_tasks.student_task_id DESC
    """

    cursor.execute(query)

    #fetch records
    task_records = cursor.fetchall()

    # close connection
    cursor.close()

    connection.close()

    # LOAD page
    return render_template(
        'student_tasks.html',
        task_records = task_records
    )

# Attendance summary 
@app.route('/attendance_summary')
def attendance_summary():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')
    # create database connection
    connection = get_database_connection()
                        
    # create cursor object
    cursor = connection.cursor(dictionary=True)

    query ="""
        SELECT 

            attendence_date,

            count(attendence_id) AS total_record,

            SUM(
                CASE 
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END 
            )AS total_present,

            SUM(
                CASE 
                    WHEN attendance_status = 'Absent'
                    THEN 1
                    ELSE 0
                END 
            )AS total_absent,

            SUM(
                 CASE 
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
                END 
            )AS total_leave

        FROM attendance

        GROUP BY attendence_date

        ORDER BY attendence_date DESC
    """

    cursor.execute(query)

    # Fetch record
    attendance_summary_records = cursor.fetchall()

    # close connection
    cursor.close()
    
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records = attendance_summary_records
    )

# Performance report page
@app.route('/performance_report')
def performance_report():

    # Check user Login
    if 'user_id' not in session:
            
        return redirect('/login')

    # create database connection
    connection = get_database_connection()
                        
    # create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query with GROUP BY and aggregate functions 
    query = """
        SELECT 

            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN student_tasks.submission_status ='Submitted'
                    THEN 1
                    ELSE 0
                END
            )AS submitted_tasks 

        FROM students

        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id

        GROUP BY 
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name

        ORDER BY total_marks DESC
    """

    cursor.execute(query)

    # fetch report data
    performance_records = cursor.fetchall()

    cursor.close()

    connection.close()

    # Load report page
    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )



if __name__=="__main__":

    app.run(debug=True)