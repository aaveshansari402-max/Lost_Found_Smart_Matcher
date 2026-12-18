
document.addEventListener("DOMContentLoaded", function () {

    // Show message when user clicks a report button
    const reportButtons = document.querySelectorAll(".hero-buttons .btn");

    reportButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            console.log("Opening item report page...");
        });
    });

    // Smooth scrolling for page links
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {
        link.addEventListener("click", function (event) {
            const target = document.querySelector(
                link.getAttribute("href")
            );

            if (target) {
                event.preventDefault();

                target.scrollIntoView({
                    behavior: "smooth"
                });
            }
        });
    });

    console.log("Lost & Found Smart Matcher is ready!");
});
