async function upload(){

    const file = document.getElementById("file").files[0]

    const data = new FormData()

    data.append("file", file)

    await fetch("/upload", {
        method:"POST",
        body:data
    })

    alert("Upload fertig")
}


async function chapters(){

    await fetch("/chapters",{method:"POST"})

    alert("Kapitel erstellt")
}


async function subchapters(){

    await fetch("/subchapters",{method:"POST"})

    alert("Unterkapitel erstellt")
}


async function veredeln(){

    await fetch("/veredeln",{method:"POST"})

    alert("Veredelung fertig")
}


async function audio(){

    await fetch("/audio",{method:"POST"})

    alert("Audio Produktion gestartet")
}