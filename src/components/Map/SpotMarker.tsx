import { MapPin } from "lucide-react";import { CATEGORY_META, SpotCategory } from "@/types";
export default function SpotMarker({category,active=false}:{category:SpotCategory;active?:boolean}){return <span className={`map-marker ${active?"active":""}`} style={{"--marker":CATEGORY_META[category].color} as React.CSSProperties}><MapPin size={18} fill="currentColor"/></span>}
