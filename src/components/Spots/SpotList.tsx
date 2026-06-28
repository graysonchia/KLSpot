import SpotCard from "./SpotCard";import { Spot } from "@/types";
export default function SpotList({spots,onHover}:{spots:Spot[];onHover:(id:string|null)=>void}){return <div className="spot-list">{spots.length?spots.map(s=><SpotCard key={s.id} spot={s} onHover={onHover}/>):<div className="empty"><span>⌖</span><h3>No spots found</h3><p>Try a wider radius or another category.</p></div>}</div>}
