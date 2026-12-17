import "./Sidebar.css";
import {
    LayoutDashboard,
    ShieldAlert,
    Map,
    Bot,
    Bell,
    BarChart3,
    Settings,
    User
} from "lucide-react";

export default function Sidebar(){

const menu=[
{icon:<LayoutDashboard size={20}/>,title:"Dashboard"},
{icon:<ShieldAlert size={20}/>,title:"Fraud Monitor"},
{icon:<Map size={20}/>,title:"Heat Map"},
{icon:<BarChart3 size={20}/>,title:"Analytics"},
{icon:<Bot size={20}/>,title:"AI Assistant"},
{icon:<Bell size={20}/>,title:"Notifications"},
{icon:<User size={20}/>,title:"Users"},
{icon:<Settings size={20}/>,title:"Settings"},
];

return(

<div className="sidebar">

<div className="logo">
<h2>AIOS</h2>
<p>Enterprise</p>
</div>

<div className="menu">

{
menu.map((item,index)=>(
<div className="menu-item" key={index}>
{item.icon}
<span>{item.title}</span>
</div>
))
}

</div>

</div>

)

}