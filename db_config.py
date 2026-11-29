import mysql.connector

# function for Database connection
def get_database_connection():

    # Database Connection Details
    connection=mysql.connector.connect(

        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user ="4ZD7bREYQQwAsBo.root",
        password="tl3No2AhcnT97CH2",
        database ="student_task_manager",
        port=4000
    )

    return connection