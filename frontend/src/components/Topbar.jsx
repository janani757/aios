import "./Topbar.css";
import {Search,Bell,UserCircle} from "lucide-react";

export default function Topbar(){

return(

<div className="topbar">

<div className="search">

<Search size={18}/>

<input
placeholder="Search Fraud..."
/>

</div>

<div className="top-icons">

<Bell/>

<UserCircle size={34}/>

</div>

</div>

)

}