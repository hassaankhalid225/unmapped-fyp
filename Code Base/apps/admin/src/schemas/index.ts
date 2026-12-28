import { z } from "zod";
import { NOT_SPECIFIED, parseMonths } from "@/lib/months";

export const loginSchema = z.object({
  email: z.string().trim().email("Enter a valid email."),
  password: z.string().min(1, "Enter your password."),
  rememberMe: z.boolean().optional(),
});

export type LoginFormValues = z.infer<typeof loginSchema>;

export const touristSpotSchema = z.object({
  name: z.string().trim().min(2, "Spot name must be at least 2 characters."),
  description: z
    .string()
    .trim()
    .min(20, "Provide a clear description (at least 20 characters)."),
  region: z.string().trim().min(2, "Select a region."),
  city: z.string().trim().min(2, "Enter the nearest city or valley hub."),
  latitude: z.coerce
    .number()
    .min(23.5, "Latitude must be within Pakistan (23.5° to 37.2° N).")
    .max(37.2, "Latitude must be within Pakistan (23.5° to 37.2° N)."),
  longitude: z.coerce
    .number()
    .min(60.8, "Longitude must be within Pakistan (60.8° to 77.9° E).")
    .max(77.9, "Longitude must be within Pakistan (60.8° to 77.9° E)."),
  category: z.enum([
    "Mountains",
    "Lakes",
    "Waterfalls",
    "Hiking Trails",
    "Viewpoints",
    "Valleys",
    "Historical Places",
    "Adventure Activities",
    "Restaurants",
    "Other",
  ]),
  estimatedVisitMinutes: z.coerce.number().int().min(5).max(1440),
  recommendedStayDays: z.coerce.number().min(0.5).max(14),
  accessibilityType: z.enum([
    "Car",
    "Jeep",
    "Motorcycle",
    "Hiking / On Foot",
    "Restricted Access",
  ]),
  accessibilityNotes: z.string().trim().min(5, "Describe road/trail access."),
  openingHours: z.string().trim().optional().default("Sunrise to Sunset"),
  entryFeePkr: z.coerce.number().min(0).max(50000),
  bestVisitingSeason: z
    .string()
    .trim()
    .refine((v) => v === NOT_SPECIFIED || parseMonths(v) !== null, {
      message: 'Write month names, such as "May – October", or "All year".',
    }),
  seasonalRestrictions: z.string().trim().min(3, "Specify seasonal restrictions or None."),
  safetyTier: z.enum(["A", "B", "C"]),
  verificationStatus: z.enum([
    "Verified",
    "Pending",
    "Under Review",
    "Rejected",
    "Archived",
  ]),
  discoverySource: z.enum([
    "AI Discovery",
    "OpenStreetMap",
    "Manual Admin",
    "TikTok Mining",
    "Instagram Mining",
    "YouTube Travel",
    "Local Guide",
    "Community Submission",
  ]),
  safetyNotes: z.string().trim().min(5, "Include safety guidance."),
  imageUrl: z.string().trim().optional(),
});

export type TouristSpotFormValues = z.infer<typeof touristSpotSchema>;

export const servicePlaceSchema = z.object({
  name: z.string().trim().min(2, "Name is required."),
  category: z.enum([
    "Restaurant",
    "Hotel & Accommodation",
    "Fuel Station",
    "Rest Area",
    "Hospital",
    "Emergency Service",
    "Vehicle Repair",
  ]),
  location: z.string().trim().min(2, "Location is required."),
  region: z.string().trim().min(2, "Region is required."),
  latitude: z.coerce.number().min(23.5).max(37.2),
  longitude: z.coerce.number().min(60.8).max(77.9),
  contactPhone: z.string().trim().optional(),
  rating: z.coerce.number().min(1).max(5),
  openingHours: z.string().trim().optional(),
  description: z.string().trim().min(10, "Provide a short description."),
  associatedDestinationOrRoute: z.string().trim().min(2),
  verificationStatus: z.enum(["Verified", "Unverified"]),
});

export type ServicePlaceFormValues = z.infer<typeof servicePlaceSchema>;

export const hazardSchema = z.object({
  title: z.string().trim().min(5, "Provide a clear hazard title."),
  type: z.enum([
    "Landslide",
    "Heavy Snowfall",
    "Flash Flood",
    "Road Closure",
    "Damaged Road",
    "Dangerous Weather",
    "Other",
  ]),
  description: z.string().trim().min(15, "Provide operational hazard details."),
  affectedLocation: z.string().trim().min(3, "Specify affected location."),
  region: z.string().trim().min(2, "Select region."),
  latitude: z.coerce.number().min(23.5).max(37.2),
  longitude: z.coerce.number().min(60.8).max(77.9),
  affectedRoute: z.string().trim().min(3, "Specify affected route/highway."),
  severity: z.enum(["Low", "Medium", "High", "Critical"]),
  expiresInHours: z.coerce.number().int().min(1).max(720),
  reportingSource: z.string().trim().min(3, "Specify reporting source."),
  alertMessageForMobile: z
    .string()
    .trim()
    .min(10, "Mobile push alert copy is required."),
});

export type HazardFormValues = z.infer<typeof hazardSchema>;

export const adminCreateSchema = z.object({
  email: z.string().trim().email("Valid email required."),
  role: z.enum(["SUPER_ADMIN", "MODERATOR"]),
});

export type AdminCreateFormValues = z.infer<typeof adminCreateSchema>;
