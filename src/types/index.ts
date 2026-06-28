export type SpotCategory = "food_drink" | "study" | "nature" | "street_art" | "hidden_gem" | "viewpoint" | "market";

export interface Review { id: string; spot_id: string; user_id: string; username: string; avatar_url: string | null; rating: number; content: string; created_at: string; }
export interface Spot { id: string; user_id: string; name: string; description: string; category: SpotCategory; address: string; latitude: number; longitude: number; cover_image_url: string | null; image_urls: string[]; upvotes: number; avg_rating: number; review_count: number; distance_meters?: number; created_at: string; is_verified?: boolean; reviews?: Review[]; upvoted_by_user?: boolean; saved_by_user?: boolean; }
export interface SpotCreate { name: string; description: string; category: SpotCategory; address: string; latitude: number; longitude: number; cover_image_url?: string | null; }

export const CATEGORY_META: Record<SpotCategory, { label: string; color: string; icon: string }> = {
  food_drink: { label: "Food & drink", color: "#F59E0B", icon: "Coffee" },
  study: { label: "Study", color: "#8B5CF6", icon: "BookOpen" },
  nature: { label: "Nature", color: "#10B981", icon: "Leaf" },
  street_art: { label: "Street art", color: "#EC4899", icon: "Palette" },
  hidden_gem: { label: "Hidden gem", color: "#F97316", icon: "Gem" },
  viewpoint: { label: "Viewpoint", color: "#3B82F6", icon: "Binoculars" },
  market: { label: "Market", color: "#EF4444", icon: "Store" },
};
