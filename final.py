import streamlit as st
import pandas as pd
import plotly.express as px

# Load the dataset
file_path = "exploded_sched.xlsx"  # Path to the Excel file
df = pd.read_excel(file_path)

# Clean the data for regular classes (remove duplicates and missing values)
df_cleaned = df.drop_duplicates(subset=["Course Title", "Hall", "Instructor", "Class_Dates", "Class_Times", "Section"], keep="first")
df_cleaned = df_cleaned.dropna(subset=["Hall", "Course Title", "Instructor", "Class_Times", "Class_Dates"])

# Clean the data for Sports Center Student Satisfaction (columns "Question" and "Rating")
df.columns = df.columns.str.strip()  # Strip spaces from column names
df = df.drop(index=0)  # Adjust this if necessary based on your data
sports_center_df = df[['Question', 'Rating']].dropna(subset=["Question", "Rating"])

# Streamlit Tabs for navigation
tab_selection = st.sidebar.radio("Select a tab", ["Regular Classes & Sports Education", "Info about Professors"])

if tab_selection == "Regular Classes & Sports Education":
    # ------------------- Regular Classes Tab -------------------
    st.header("Regular Classes")

    # Filter for Regular Classes Hall selection
    hall_filter_regular = st.selectbox("Select Regular Hall", df_cleaned[~df_cleaned["Course Title"].str.contains("Physical Education:")]["Hall"].unique())

    # Filter for Class Time selection for Regular Classes
    class_time_filter_regular = st.selectbox("Select Class Time for Regular Classes", df_cleaned[~df_cleaned["Course Title"].str.contains("Physical Education:")]["Class_Times"].unique())

    # Filter for Days selection with custom sorting for Regular Classes
    days_filter_regular = st.selectbox("Select Day for Regular Classes", ["M", "T", "W", "Th", "F", "St"])

    # Filter the data for regular subjects based on Hall, Class Time, and Day
    filtered_df_regular = df_cleaned[(df_cleaned["Hall"] == hall_filter_regular) & 
                                     (df_cleaned["Class_Times"] == class_time_filter_regular) & 
                                     (df_cleaned["Days"] == days_filter_regular) & 
                                     (~df_cleaned["Course Title"].str.contains("Physical Education:"))]

    # Sort by Class Dates for Regular Classes
    filtered_df_regular_sorted = filtered_df_regular.sort_values(by=["Class_Dates", "Days"])

    # Display the filtered results for regular classes
    st.write(f"Regular Courses scheduled in {hall_filter_regular} at {class_time_filter_regular} on {days_filter_regular}:")
    st.dataframe(filtered_df_regular_sorted[["Course Title", "Instructor", "Class_Dates", "Class_Times", "Days"]])

   # --- Top 5 Busiest Halls ---
    hall_counts_regular = df_cleaned["Hall"].value_counts()
    top_5_busiest_halls = hall_counts_regular.head(5)

    pastel_colors = ['#FFB3B3', '#FFCC99', '#B3E6B3', '#99CCFF', '#FF99CC']  # Light pastel colors

    fig_busiest = px.pie(
        names=top_5_busiest_halls.index,
        values=top_5_busiest_halls.values,
        color=top_5_busiest_halls.index,
        color_discrete_sequence=pastel_colors,
        hole=0.3,
        title="Top 5 Busiest Halls by Number of Classes"
    )

    fig_busiest.update_traces(textinfo="value", textfont=dict(size=14, color="black"))
    fig_busiest.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=400, width=400)
    st.plotly_chart(fig_busiest)

    # --- Top 5 Least Busy Halls ---
    top_5_least_busy_halls = hall_counts_regular.tail(5)

    fig_least_busy = px.pie(
        names=top_5_least_busy_halls.index,
        values=top_5_least_busy_halls.values,
        color=top_5_least_busy_halls.index,
        color_discrete_sequence=pastel_colors,
        hole=0.3,
        title="Top 5 Least Busy Halls by Number of Classes"
    )

    fig_least_busy.update_traces(textinfo="value", textfont=dict(size=14, color="black"))
    fig_least_busy.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=400, width=400)
    st.plotly_chart(fig_least_busy)


if tab_selection == "Regular Classes & Sports Education":
    # ------------------- Physical Education Tab -------------------

    # Фильтр для выбора дня и времени для свободных холлов
    st.subheader("Free Halls Selection")

    # Фильтр для выбора дня недели
    days_filter_free_halls = st.selectbox("Select Day for Free Halls", ["M", "T", "W", "Th", "F", "St"])

    # Фильтр для выбора времени
    class_time_filter_free_halls = st.selectbox("Select Class Time for Free Halls", df_cleaned["Class_Times"].unique())

    # Получаем список всех холлов
    all_halls = df_cleaned["Hall"].unique()

    # Фильтруем данные по выбранным дню и времени, исключая занятия физического воспитания
    free_halls = df_cleaned[~df_cleaned["Course Title"].str.contains("Physical Education:") & 
                            (df_cleaned["Class_Times"] == class_time_filter_free_halls) & 
                            (df_cleaned["Days"] == days_filter_free_halls)]

    # Если нет информации по выбранному времени и дню, показываем все холлы, которые не заняты
    if free_halls.empty:
        st.write("No data available for the selected time and day. Showing all halls that are not used.")
        
        # Определяем холлы, которые не заняты в выбранный день и время
        busy_halls = df_cleaned[(df_cleaned["Class_Times"] == class_time_filter_free_halls) & 
                               (df_cleaned["Days"] == days_filter_free_halls)]["Hall"].unique()

        # Холлы, которые не заняты
        available_halls = [hall for hall in all_halls if hall not in busy_halls]

        # Создаем DataFrame для отображения свободных холлов
        available_halls_df = pd.DataFrame(available_halls, columns=["Hall"])

        # Отображаем таблицу с количеством свободных слотов по холлам
        st.write("Free Halls at the selected time and day:")
        available_halls_df["Number of Free Slots"] = [1] * len(available_halls_df)  # Все холлы свободны, значит 1 слот
        st.dataframe(available_halls_df)

        # Строим столбчатую диаграмму для визуализации свободных холлов
        fig_free_halls = px.bar(
            available_halls_df,
            x="Hall",
            y="Number of Free Slots",
            title="Free Halls at Selected Time and Day",
            labels={"Number of Free Slots": "Free Slots", "Hall": "Hall"}
        )
        st.plotly_chart(fig_free_halls)

    else:
        # Группируем данные по холлам и считаем количество свободных слотов
        free_hall_counts = free_halls["Hall"].value_counts()

        # Отображаем таблицу с количеством свободных слотов по холлам
        st.write("Free Halls at the selected time and day:")
        free_halls_display = pd.DataFrame(free_hall_counts).reset_index()
        free_halls_display.columns = ["Hall", "Number of Free Slots"]
        st.dataframe(free_halls_display)

        # Строим столбчатую диаграмму для визуализации свободных холлов
        fig_free_halls = px.bar(
            free_halls_display,
            x="Hall",
            y="Number of Free Slots",
            title="Free Halls at Selected Time and Day",
            labels={"Number of Free Slots": "Free Slots", "Hall": "Hall"}
        )
        st.plotly_chart(fig_free_halls)

    # Фильтры для занятий физического воспитания
    st.header("Physical Education")
    hall_filter_sports = st.selectbox("Select Sports Hall", df_cleaned[df_cleaned["Course Title"].str.contains("Physical Education:")]["Hall"].unique())

    class_time_filter_sports = st.selectbox("Select Class Time for Sports Classes", df_cleaned[df_cleaned["Course Title"].str.contains("Physical Education:")]["Class_Times"].unique())

    days_filter_sports = st.selectbox("Select Day for Sports Classes", ["M", "T", "W", "Th", "F", "St"])

    filtered_df_sports = df_cleaned[(df_cleaned["Hall"] == hall_filter_sports) & 
                                    (df_cleaned["Class_Times"] == class_time_filter_sports) & 
                                    (df_cleaned["Days"] == days_filter_sports) & 
                                    (df_cleaned["Course Title"].str.contains("Physical Education:"))]

    filtered_df_sports_sorted = filtered_df_sports.sort_values(by=["Class_Dates", "Days"])

    st.write(f"Sports Courses scheduled in {hall_filter_sports} at {class_time_filter_sports} on {days_filter_sports}:")
    st.dataframe(filtered_df_sports_sorted[["Course Title", "Instructor", "Class_Dates", "Class_Times", "Days"]])

    # --- Sports Center Student Satisfaction ---
    st.header("Sports Center Student Satisfaction")

    question_filter = st.selectbox("Select a Question", sports_center_df["Question"].unique())

    rating_for_question = sports_center_df[sports_center_df["Question"] == question_filter]["Rating"].values[0]

    st.write(f"Question: {question_filter}")
    st.write(f"Rating: {rating_for_question}")

elif tab_selection == "Info about Professors":
    # ------------------- Info about Professors Tab -------------------
    st.header("Professor Workload Statistics")

    # Filter for selecting a professor
    professor_filter = st.selectbox("Select a Professor", df_cleaned["Instructor"].unique())

    # Filter data for the selected professor
    professor_data = df_cleaned[df_cleaned["Instructor"] == professor_filter]

    # Count the number of classes per Course Title and Day
    professor_lessons_by_day = professor_data.groupby(["Course Title", "Days"]).size().reset_index(name="Number of Classes")

    # Plot a bar chart showing the number of classes the professor teaches per Course Title and Day
    fig_professor = px.bar(
        professor_lessons_by_day,
        x="Course Title",
        y="Number of Classes",
        color="Days",
        title=f"Number of Classes Taught by {professor_filter} (by Day and Course Title)",
        labels={"Number of Classes": "Classes Taught", "Course Title": "Course Title", "Days": "Day"}
    )
    st.plotly_chart(fig_professor)

    # --- Top 5 Most Busy Professors ---
    professor_counts = df_cleaned["Instructor"].value_counts()
    top_5_professors = professor_counts.head(5)
    
    pastel_colors = ['#FFB3B3', '#FFCC99', '#B3E6B3', '#99CCFF', '#FF99CC']
    
    fig_professor_top_5 = px.pie(
        names=top_5_professors.index,
        values=top_5_professors.values,
        color=top_5_professors.index,
        color_discrete_sequence=pastel_colors,
        hole=0.3,
        title="Top 5 Most Busy Professors"
    )

    fig_professor_top_5.update_traces(textinfo="value", textfont=dict(size=14, color="black"))
    fig_professor_top_5.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=400, width=400)
    st.plotly_chart(fig_professor_top_5)
