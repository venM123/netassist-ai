const vendorE1 = document.getElementById("vendor");
const issueE1 = document.getElementById("issue");
const btnE1 = document.getElementById("analyzeBtn");
const outE1 = document.getElementById("output");
const statusE1 = document.getElementById("status");



function setLoading(isLoading) {
    btnE1.disabled = isLoading;
    statusE1.textContent = isLoading ? "Working...." :"";
}

btnE1.addEventListener("click", async() =>{
    const vendor = vendorE1.value; 
    const issue = issueE1.value.trim();

    if(issue.length < 10){
        outE1.textContent = "Input is too short, please atleast enter 10 characters describing the issue";
        return;
    }

    setLoading(true);
    outE1.textContent= "";

    try{
        const res = await fetch("/api/analyze",{
            method: "POST",
            headers: {"Content-Type":"application/json"},
            body:JSON.stringify({vendor,issue})
        });

        if(!res.ok){
            const text = await res.text();
            throw new Error(text || `HTP ${res.status}`);
        }

        const data = await res.json();
        outE1.textContent = data.result;
    } catch (err){
        outE1.textContent = "Error:\n" + (err?.message || String(err));

    } finally {
        setLoading(false);
    }
});