import { MOCK_REVIEWS, MOCK_SPOTS } from "./mock-data";
import { Review, Spot, SpotCreate } from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8007/api";
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { "Content-Type":"application/json", ...(init?.headers || {}) } });
  if (!response.ok) throw new Error((await response.text()) || `Request failed: ${response.status}`);
  return response.json();
}
export async function getSpots(params: Record<string, string | number | undefined> = {}): Promise<Spot[]> {
  try { const q = new URLSearchParams(Object.entries(params).filter(([,v])=>v!==undefined).map(([k,v])=>[k,String(v)])); return await request<Spot[]>(`/spots?${q}`); }
  catch { let spots=[...MOCK_SPOTS]; if(params.category) spots=spots.filter(s=>s.category===params.category); if(params.search){const q=String(params.search).toLowerCase(); spots=spots.filter(s=>(s.name+s.description+s.address).toLowerCase().includes(q));} return spots; }
}
export async function getSpot(id:string): Promise<Spot> { try{return await request<Spot>(`/spots/${id}`);}catch{const spot=MOCK_SPOTS.find(s=>s.id===id)||MOCK_SPOTS[0]; return {...spot,reviews:MOCK_REVIEWS.map(r=>({...r,spot_id:spot.id}))};} }
export const createSpot=(data:SpotCreate)=>request<Spot>("/spots",{method:"POST",body:JSON.stringify(data)});
export const upvoteSpot=(id:string)=>request<{upvoted:boolean;count:number}>(`/spots/${id}/upvote`,{method:"POST"});
export const saveSpot=(id:string)=>request<{saved:boolean}>(`/spots/${id}/save`,{method:"POST"});
export const getReviews=(id:string)=>request<Review[]>(`/reviews/spot/${id}`);
export const createReview=(data:{spot_id:string;rating:number;content:string})=>request<Review>("/reviews",{method:"POST",body:JSON.stringify(data)});
export async function uploadImage(file:File){const form=new FormData();form.append("file",file);const res=await fetch(`${API_URL}/upload/image`,{method:"POST",body:form});if(!res.ok)throw new Error("Upload failed");return res.json() as Promise<{url:string}>;}
