
const API_URL = "/api/students";




const form = document.getElementById("studentForm");

const nameInput = document.getElementById("full_name");
const emailInput = document.getElementById("email");
const phoneInput = document.getElementById("phone");
const courseInput = document.getElementById("course");

const studentId = document.getElementById("studentId");

const tableBody = document.getElementById("studentTable");

const searchInput = document.getElementById("search");

const submitBtn = document.getElementById("submitBtn");

const cancelBtn = document.getElementById("cancelEdit");




// Load Students When Page Opens


document.addEventListener("DOMContentLoaded", () => {
    loadStudents();
});




// GET ALL STUDENTS


async function loadStudents() {

    try {

        const response = await fetch(API_URL);

        const students = await response.json();

        displayStudents(students);

        updateDashboard(students);


    } catch(error) {

        console.log(error);

        alert("Unable to load students");

    }

}





// DISPLAY STUDENTS TABLE


function displayStudents(students) {


    tableBody.innerHTML = "";


    if(students.length === 0){

        tableBody.innerHTML = `
            <tr>
                <td colspan="6" class="empty">
                    No Students Found
                </td>
            </tr>
        `;

        return;

    }



    students.forEach(student => {


        const row = document.createElement("tr");


        row.innerHTML = `

            <td>${student.full_name}</td>

            <td>${student.email}</td>

            <td>${student.phone}</td>

            <td>${student.course}</td>

            <td>${student.enrolled_on}</td>

            <td>

                <button 
                class="edit-btn"
                onclick="editStudent(${student.id})">
                    Edit
                </button>


                <button 
                class="delete-btn"
                onclick="deleteStudent(${student.id})">
                    Delete
                </button>

            </td>

        `;


        tableBody.appendChild(row);


    });


}





// ADD / UPDATE STUDENT


form.addEventListener("submit", async function(event){

    event.preventDefault();



    const student = {

        full_name:nameInput.value.trim(),

        email:emailInput.value.trim(),

        phone:phoneInput.value.trim(),

        course:courseInput.value

    };



    let method = "POST";

    let url = API_URL;



    if(studentId.value){

        method = "PUT";

        url = `${API_URL}/${studentId.value}`;

    }



    try{


        const response = await fetch(url,{

            method:method,

            headers:{

                "Content-Type":"application/json"

            },

            body:JSON.stringify(student)

        });



        const result = await response.json();



        if(!response.ok){

            alert(result.error);

            return;

        }



        alert(result.message);


        clearForm();


        loadStudents();



    }

    catch(error){

        console.log(error);

        alert("Server error");

    }



});






// EDIT STUDENT


async function editStudent(id){


    try{


        const response = await fetch(API_URL);


        const students = await response.json();


        const student = students.find(
            item => item.id === id
        );


        if(student){


            studentId.value = student.id;


            nameInput.value = student.full_name;


            emailInput.value = student.email;


            phoneInput.value = student.phone;


            courseInput.value = student.course;



            submitBtn.innerText = "Update Student";


            cancelBtn.style.display="block";

        }



    }

    catch(error){

        console.log(error);

    }


}






// DELETE STUDENT


async function deleteStudent(id){


    const confirmDelete = confirm(
        "Are you sure you want to delete this student?"
    );


    if(!confirmDelete){

        return;

    }



    try{


        const response = await fetch(
            `${API_URL}/${id}`,
            {
                method:"DELETE"
            }
        );


        const result = await response.json();



        alert(result.message);



        loadStudents();



    }

    catch(error){

        console.log(error);

        alert("Delete failed");

    }


}





// SEARCH


searchInput.addEventListener(
    "keyup",
    async function(){


        const value = searchInput.value.trim();



        if(value === ""){

            loadStudents();

            return;

        }



        try{


            const response = await fetch(
                `${API_URL}/search?q=${value}`
            );


            const students = await response.json();


            displayStudents(students);


        }


        catch(error){

            console.log(error);

        }


    }

);





// DASHBOARD UPDATE


function updateDashboard(students){



    document.getElementById(
        "totalStudents"
    ).innerText = students.length;



    let python = 0;

    let java = 0;

    let other = 0;



    students.forEach(student => {


        let course = student.course.toLowerCase();



        if(course === "python"){

            python++;

        }

        else if(course === "java"){

            java++;

        }

        else{

            other++;

        }


    });



    document.getElementById(
        "pythonCount"
    ).innerText = python;



    document.getElementById(
        "javaCount"
    ).innerText = java;



    document.getElementById(
        "otherCount"
    ).innerText = other;



}






// CLEAR FORM


function clearForm(){


    form.reset();


    studentId.value="";


    submitBtn.innerText="Add Student";


    cancelBtn.style.display="none";


}





// CANCEL EDIT


cancelBtn.addEventListener(
    "click",
    function(){

        clearForm();

    }
);