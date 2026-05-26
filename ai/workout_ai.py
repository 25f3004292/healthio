def generate_workout(goal, level, location, duration, rest):

    workouts = {
        "Beginner":[
            ("Jumping Jacks",30,20),
            ("Push Ups",30,25),
            ("Squats",40,30),
            ("Plank",30,20),
        ],

        "Intermediate":[
            ("Burpees",40,40),
            ("Push Ups",45,35),
            ("Lunges",45,35),
            ("Mountain Climbers",40,40),
        ],

        "Advanced":[
            ("Burpees",60,60),
            ("Pull Ups",45,50),
            ("Jump Squats",50,45),
            ("Plank",60,40),
        ]
    }

    plan = []

    for name,time,cal in workouts[level]:
        plan.append({
            "name": name,
            "time": time,
            "cal": cal,
            "rest": rest
        })

    return plan