import { Search, X } from "lucide-react";
export default function SearchBar({value,onChange}:{value:string;onChange:(v:string)=>void}){return <label className="search-bar"><Search size={19}/><input value={value} onChange={e=>onChange(e.target.value)} placeholder="Search spots or neighbourhoods"/>{value&&<button onClick={()=>onChange("")} aria-label="Clear"><X size={16}/></button>}</label>}
