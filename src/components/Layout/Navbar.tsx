"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Compass, Map, Plus, UserRound } from "lucide-react";

export default function Navbar(){
 const path=usePathname();
 const links=[{href:"/map",label:"Explore",icon:Map},{href:"/add-spot",label:"Pin a spot",icon:Plus},{href:"/profile",label:"Profile",icon:UserRound}];
 return <header className="nav-shell"><Link href="/" className="brand"><span className="brand-mark"><Compass size={20}/></span>KL<span>Spot</span></Link><nav>{links.map(({href,label,icon:Icon})=><Link key={href} href={href} className={path===href?"active":""}><Icon size={17}/><span>{label}</span></Link>)}</nav></header>
}
