function findMosques() {
    navigator.geolocation.getCurrentPosition(position => {

        fetch("http://localhost:5000/nearby", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                lat: position.coords.latitude,
                lng: position.coords.longitude
            })
        })
        .then(res => res.json())
        .then(data => {
            let html = "";
            data.forEach(mosque => {
                html += `
                    <div>
                        <h3>${mosque.name}</h3>
                        <p>${mosque.address}</p>
                        <p>Status: ${mosque.women_allowed}</p>
                        <button onclick="openMap(${mosque.lat}, ${mosque.lng})">
                            Open in Maps
                        </button>
                        <button onclick="update('${mosque.place_id}')">
                            Mark Women Allowed
                        </button>
                        <hr>
                    </div>
                `;
            });
            document.getElementById("results").innerHTML = html;
        });

    });
}

function openMap(lat, lng) {
    window.open(`https://www.google.com/maps?q=${lat},${lng}`, "_blank");
}

function update(place_id) {
    fetch("http://localhost:5000/update", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            place_id: place_id,
            women_allowed: "Allowed"
        })
    }).then(() => alert("Updated!"));
}
