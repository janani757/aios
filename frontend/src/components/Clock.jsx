import { useEffect,useState } from "react";

function Clock(){

const [time,setTime]=useState(new Date());

useEffect(()=>{

const t=setInterval(()=>{

setTime(new Date());

},1000);

return ()=>clearInterval(t);

},[]);

return(

<div className="clock">

{time.toLocaleString()}

</div>

)

}

export default Clock;