document.getElementById('doctor_email').addEventListener(
    'change',function(){
        const doctor=this.value;
        fetch('/get-slots/${doctor}')
        .then(res=>res.json())
        .then(data=>{
            const timeSelect=document.getElementById('time');
            timeSelect.inneerHTML='';
            data.slots.forEach(slot => {
                const option=document.createElement('option');
                option.value=slot[1];
                option.textContent='${slot[0]} - ${slot[1]}';
                timeSelect.appendChild(option);
            });
        });
    });