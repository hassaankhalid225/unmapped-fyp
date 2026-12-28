"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  AlertCircle,
  Compass,
  Eye,
  EyeOff,
  Loader2,
  Lock,
  Mountain,
  ShieldCheck,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { loginSchema, type LoginFormValues } from "@/schemas";

export default function AdminLoginPage() {
  const router = useRouter();
  const [showPassword, setShowPassword] = React.useState(false);
  const [serverError, setServerError] = React.useState<string | null>(null);
  const [forgotOpen, setForgotOpen] = React.useState(false);
  const [ready, setReady] = React.useState(false);
  React.useEffect(() => setReady(true), []);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
      rememberMe: true,
    },
  });

  const rememberMe = watch("rememberMe");

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      });

      const data = (await response.json()) as { error?: string };
      if (!response.ok) {
        setServerError(data.error || "Authentication failed. Verify your credentials.");
        return;
      }

      const params = new URLSearchParams(window.location.search);
      const nextUrl = params.get("next");
      router.push(nextUrl && /^\/[\w-]/.test(nextUrl) ? nextUrl : "/dashboard");
      router.refresh();
    } catch {
      setServerError("Network error while contacting authentication service.");
    }
  };

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      {/* Left Brand / Pakistan Topographic Command Column */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-[#0B162C] p-10 text-slate-100 lg:flex">
        <div className="topo-pattern pointer-events-none absolute inset-0 opacity-40" />
        <div className="relative z-10 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-lg">
            <Mountain className="h-5 w-5" />
          </div>
          <div>
            <div className="text-base font-bold tracking-wider text-white">
              UNMAPPED
            </div>
            <div className="text-xs text-blue-300">
              Admin Operations & Safety Console
            </div>
          </div>
        </div>

        <div className="relative z-10 max-w-md space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-500/30 bg-blue-500/10 px-3 py-1 text-xs font-medium text-blue-200">
            <Compass className="h-3.5 w-3.5" />
            Discover the Pakistan maps don&apos;t show.
          </div>
          <h1 className="text-3xl font-bold leading-tight tracking-tight text-white">
            Verification, Spatial Safety & Tourism Intelligence for Pakistan.
          </h1>
          <p className="text-sm leading-relaxed text-slate-300">
            Review AI-discovered mountain locations, complete the 5-point check,
            publish safety alerts to the app, and see who changed what.
          </p>

          <div className="grid grid-cols-2 gap-3 pt-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-white">
                <ShieldCheck className="h-4 w-4 text-emerald-400" />
                5-Point Verification
              </div>
              <p className="mt-1 text-[11px] text-slate-400">
                Dual-source confirmation &amp; 200m satellite pinpoint gating.
              </p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-3.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-white">
                <Lock className="h-4 w-4 text-blue-400" />
                Role-Based Access
              </div>
              <p className="mt-1 text-[11px] text-slate-400">
                Only administrators and moderators can enter.
              </p>
            </div>
          </div>
        </div>

        <div className="relative z-10 flex items-center justify-between border-t border-slate-800 pt-5 text-xs text-slate-400">
          <span>UNMAPPED Final Year Project · Admin Panel v0.1</span>
          <span className="font-mono text-[11px]">35.8819° N, 74.4643° E</span>
        </div>
      </div>

      {/* Right Sign-In Form */}
      <div className="flex items-center justify-center bg-background p-6 sm:p-10">
        <div className="w-full max-w-md space-y-6">
          <div className="flex items-center gap-2.5 lg:hidden">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Mountain className="h-5 w-5" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-wider">UNMAPPED</div>
              <div className="text-[11px] text-muted-foreground">
                Admin Operations Panel
              </div>
            </div>
          </div>

          <div className="space-y-1.5">
            <h2 className="text-2xl font-bold tracking-tight">
              Administrator Sign In
            </h2>
            <p className="text-sm text-muted-foreground">
              Authenticate with your configured UNMAPPED administrator account.
            </p>
          </div>

          {serverError && (
            <div
              role="alert"
              className="flex items-start gap-2.5 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700 dark:border-red-900 dark:bg-red-950/50 dark:text-red-300"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{serverError}</span>
            </div>
          )}

          <form
            // "post" keeps the password out of the address bar if the page is not ready yet.
            method="post"
            onSubmit={handleSubmit(onSubmit)}
            className="space-y-4"
            noValidate
          >
            <div className="space-y-1.5">
              <Label htmlFor="email">Administrator Email</Label>
              <Input
                id="email"
                type="email"
                autoComplete="email"
                placeholder="admin@unmapped.pk"
                {...register("email")}
              />
              {errors.email && (
                <p className="text-xs text-destructive">{errors.email.message}</p>
              )}
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <Label htmlFor="password">Password</Label>
                <button
                  type="button"
                  onClick={() => setForgotOpen(true)}
                  className="text-xs font-medium text-accent hover:underline"
                >
                  Forgot password?
                </button>
              </div>
              <div className="relative">
                <Input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  className="pr-10"
                  {...register("password")}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  className="absolute right-2.5 top-2.5 text-muted-foreground hover:text-foreground"
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </button>
              </div>
              {errors.password && (
                <p className="text-xs text-destructive">
                  {errors.password.message}
                </p>
              )}
            </div>

            <div className="flex items-center gap-2">
              <Checkbox
                id="rememberMe"
                checked={Boolean(rememberMe)}
                onCheckedChange={(checked) =>
                  setValue("rememberMe", Boolean(checked))
                }
              />
              <Label htmlFor="rememberMe" className="cursor-pointer font-normal">
                Keep session active for 7 days on this trusted device
              </Label>
            </div>

            <Button
              type="submit"
              className="w-full"
              size="lg"
              disabled={!ready || isSubmitting}
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Verifying credentials…
                </>
              ) : (
                "Sign In to Admin Panel"
              )}
            </Button>
          </form>

          <p className="rounded-xl border border-border bg-muted/40 p-3.5 text-xs text-muted-foreground">
            Only administrators and moderators can sign in. The password is
            checked by the UNMAPPED backend.
          </p>
        </div>
      </div>

      <Dialog open={forgotOpen} onOpenChange={setForgotOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle>Forgot Your Password?</DialogTitle>
            <DialogDescription>
              Your admin account is the same as your UNMAPPED app account. The
              main administrator&apos;s password is set on the server; other
              staff should ask the main administrator for help.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setForgotOpen(false)}>
              Close
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
