// ======================================
// Typing Animation
// ======================================

// Full text that will appear
const text = "Smart Resume Analyzer";

// Heading element
const heading=document.getElementById("heading");

if(heading){

    heading.innerHTML="";

}

// Keeps track of current character
let index = 0;

// Function
function typeWriter() {

    if (index < text.length) {

        heading.innerHTML += text.charAt(index);

        index++;

        setTimeout(typeWriter,100);

    }

}

// Start animation
if(heading){

    typeWriter();

}
// ======================================
// Logo Animation
// ======================================

window.onload = function () {

    const logo = document.querySelector(".image");

    if (logo) {
        logo.style.opacity = "1";
        logo.style.transform = "translateX(0px)";
    }

}

// Fade In Animation

window.addEventListener("load",function(){

    const elements=document.querySelectorAll(".fade-in");

    elements.forEach(function(item){

        item.classList.add("show");

    });

});

// Navbar Shadow

window.addEventListener("scroll",function(){

    const navbar=document.querySelector(".button-containers");

    if(window.scrollY>30){

        navbar.classList.add("scrolled");

    }

    else{

        navbar.classList.remove("scrolled");

    }

});

window.addEventListener("load",function(){

    setTimeout(function(){

        alert("Welcome to Smart Resume Analyzer!");

    },800);

});


document.querySelectorAll(".file-input").forEach(function(input) {

    input.addEventListener("change", function() {

        const removeButton = this.nextElementSibling;

        if (this.files.length > 0) {
            removeButton.disabled = false;
        } else {
            removeButton.disabled = true;
        }

    });

});

function removeFileInput(button) {

    const fileInput = button.previousElementSibling;

    fileInput.value = "";

    button.disabled = true;
}