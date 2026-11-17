"use client";

import { useState, useMemo, useRef } from "react";
import Link from "next/link";

// ---------------------------------------------------------------------------
// DATASETS & TYPES
// ---------------------------------------------------------------------------
type RegionKey = "all" | "swat" | "murree";
type StatusKey = "completed" | "generated" | "all";
type TimeframeKey = "monthly" | "weekly";
type MonthKey = "feb" | "jan" | "dec";

interface ActivityRow {
  id: string;
  name: string;
  region: string;
  author: string;
  date: string;
  rawDate: string; // ISO date for filtering & sorting
  items: number;
  amount: number;
  status: "Delivered" | "Under Review" | "Pending";
  dayPeriod: "Today" | "This Week" | "This Month";
}

const INITIAL_ACTIVITIES: ActivityRow[] = [
  {
    id: "#UNM-26839628288",
    name: "Tauda Cheena Springs",
    region: "Swat / Malam Jabba",
    author: "Muhammed Fateh",
    date: "22 Dec 2026 at 11:20",
    rawDate: "2026-12-22T11:20:00Z",
    items: 200,
    amount: 5576.90,
    status: "Delivered",
    dayPeriod: "Today",
  },
  {
    id: "#UNM-26839628289",
    name: "Taza Bukari High Ridge",
    region: "Bahrain Valley",
    author: "Mukarram Kazi",
    date: "22 Dec 2026 at 11:30",
    rawDate: "2026-12-22T11:30:00Z",
    items: 1050,
    amount: 5576.90,
    status: "Delivered",
    dayPeriod: "Today",
  },
  {
    id: "#UNM-26839628290",
    name: "Al Taraz Secret Meadow",
    region: "Murree / Galiyat",
    author: "Muhammad Khan",
    date: "22 Dec 2026 at 13:20",
    rawDate: "2026-12-22T13:20:00Z",
    items: 2090,
    amount: 5576.90,
    status: "Delivered",
    dayPeriod: "Today",
  },
  {
    id: "#UNM-26839628291",
    name: "Daral Lake Hidden Pass",
    region: "Upper Swat Valley",
    author: "Bilal Ahmed",
    date: "21 Dec 2026 at 14:15",
    rawDate: "2026-12-21T14:15:00Z",
    items: 450,
    amount: 3210.00,
    status: "Delivered",
    dayPeriod: "This Week",
  },
  {
    id: "#UNM-26839628292",
    name: "Mushkpuri Pine Ledge",
    region: "Galiyat Forest Trail",
    author: "Zainab Bibi",
    date: "20 Dec 2026 at 15:40",
    rawDate: "2026-12-20T15:40:00Z",
    items: 320,
    amount: 4890.00,
    status: "Delivered",
    dayPeriod: "This Week",
  },
  {
    id: "#UNM-26839628293",
    name: "Gabin Jabba Stream Walk",
    region: "Matta / Swat",
    author: "Hamza Tariq",
    date: "19 Dec 2026 at 09:15",
    rawDate: "2026-12-19T09:15:00Z",
    items: 680,
    amount: 2750.00,
    status: "Under Review",
    dayPeriod: "This Week",
  },
  {
    id: "#UNM-26839628294",
    name: "Nathiagali Pipeline Path",
    region: "Galiyat Valley",
    author: "Sara Noor",
    date: "18 Dec 2026 at 16:00",
    rawDate: "2026-12-18T16:00:00Z",
    items: 510,
    amount: 6120.00,
    status: "Delivered",
    dayPeriod: "This Month",
  },
  {
    id: "#UNM-26839628295",
    name: "White Palace Stream Cave",
    region: "Marghuzar Swat",
    author: "Daniyal Aslam",
    date: "17 Dec 2026 at 12:45",
    rawDate: "2026-12-17T12:45:00Z",
    items: 180,
    amount: 1890.00,
    status: "Under Review",
    dayPeriod: "This Month",
  },
];

// 30 Days of data points for Line Chart
const REGION_LINE_DATA: Record<
  RegionKey,
  {
    total: string;
    trend: string;
    subtext: string;
    current: number[];
    previous: number[];
  }
> = {
  all: {
    total: "12,120.00",
    trend: "+15%",
    subtext: "Excellent job on your order 💪",
    current: [
      750, 1150, 1100, 1450, 1250, 1550, 1150, 1300, 1600, 1450, 1150, 1500,
      1350, 1450, 1250, 1750, 1600, 1700, 1900, 2000, 2500, 2400, 2000, 2100,
      1750, 2200, 2400, 2300, 2600, 2750,
    ],
    previous: [
      650, 750, 600, 800, 700, 880, 800, 1100, 950, 1150, 1000, 1250, 1100,
      1300, 1200, 1350, 1200, 1400, 1250, 1380, 1200, 1350, 1150, 1250, 1100,
      1300, 1200, 1400, 1350, 1450,
    ],
  },
  swat: {
    total: "7,450.00",
    trend: "+22%",
    subtext: "High exploration across Malam Jabba & Kalam 🏔️",
    current: [
      450, 700, 680, 900, 800, 950, 720, 850, 1050, 920, 750, 980, 880, 940,
      800, 1150, 1050, 1120, 1250, 1320, 1650, 1580, 1300, 1380, 1150, 1450,
      1580, 1520, 1700, 1820,
    ],
    previous: [
      380, 480, 400, 520, 460, 580, 520, 710, 620, 750, 650, 810, 720, 850,
      780, 880, 790, 920, 820, 900, 780, 880, 750, 820, 710, 850, 780, 910,
      880, 950,
    ],
  },
  murree: {
    total: "4,670.00",
    trend: "+8%",
    subtext: "Steady weekend family routes on Murree Expressway 🌲",
    current: [
      300, 450, 420, 550, 450, 600, 430, 450, 550, 530, 400, 520, 470, 510,
      450, 600, 550, 580, 650, 680, 850, 820, 700, 720, 600, 750, 820, 780,
      900, 930,
    ],
    previous: [
      270, 270, 200, 280, 240, 300, 280, 390, 330, 400, 350, 440, 380, 450,
      420, 470, 410, 480, 430, 480, 420, 470, 400, 430, 390, 450, 420, 490,
      470, 500,
    ],
  },
};

// Gauges dataset by month
const MONTH_GAUGES: Record<
  MonthKey,
  { completed: number; returnReview: number; cancelHazard: number }
> = {
  feb: { completed: 82, returnReview: 10, cancelHazard: 40 },
  jan: { completed: 76, returnReview: 14, cancelHazard: 28 },
  dec: { completed: 69, returnReview: 21, cancelHazard: 35 },
};

// Revenue profile dataset
const REVENUE_DATA = {
  monthly: {
    amount: "$25,843.45",
    trend: "+11%",
    subtext: "Your performance is excellent 👌",
    points: [
      { label: "Jan, 01", val: 3200, x: 45, y: 185 },
      { label: "Jan, 07", val: 5400, x: 110, y: 178 },
      { label: "Jan, 14", val: 12800, x: 175, y: 155 },
      { label: "Jan, 21", val: 24500, x: 240, y: 105 },
      { label: "Jan, 28", val: 48900, x: 300, y: 35 },
    ],
  },
  quarterly: {
    amount: "$78,210.00",
    trend: "+19%",
    subtext: "Quarterly travel volume is pacing ahead 🌟",
    points: [
      { label: "Q1", val: 18000, x: 45, y: 165 },
      { label: "Q2", val: 34000, x: 110, y: 135 },
      { label: "Q3", val: 52000, x: 200, y: 85 },
      { label: "Q4", val: 78000, x: 300, y: 30 },
    ],
  },
};

// ---------------------------------------------------------------------------
// CIRCULAR GAUGE COMPONENT
// ---------------------------------------------------------------------------
function AnimatedCircularGauge({
  percent,
  strokeColor,
  label,
}: {
  percent: number;
  strokeColor: string;
  label: string;
}) {
  const radius = 28;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (percent / 100) * circumference;

  return (
    <div className="flex flex-col items-center group cursor-pointer transition hover:scale-105">
      <div className="relative h-20 w-20">
        <svg className="h-full w-full -rotate-90" viewBox="0 0 72 72">
          <circle
            cx="36"
            cy="36"
            r={radius}
            fill="none"
            stroke="#f1f5f9"
            strokeWidth="5.5"
          />
          <circle
            cx="36"
            cy="36"
            r={radius}
            fill="none"
            stroke={strokeColor}
            strokeWidth="5.5"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-sm font-extrabold text-slate-900">{percent}%</span>
        </div>
      </div>
      <span className="mt-2 text-center text-[11px] font-medium leading-tight text-slate-500">
        {label}
      </span>
    </div>
  );
}

// ---------------------------------------------------------------------------
// MAIN INTERACTIVE DASHBOARD VIEW
// ---------------------------------------------------------------------------
export function DashboardView() {
  // Region & Filter states
  const [region, setRegion] = useState<RegionKey>("all");
  const [tripStatus, setTripStatus] = useState<StatusKey>("completed");
  const [timeframe, setTimeframe] = useState<TimeframeKey>("monthly");
  const [monthKey, setMonthKey] = useState<MonthKey>("feb");
  const [revenuePeriod, setRevenuePeriod] = useState<"monthly" | "quarterly">("monthly");

  // Interactive Chart Tooltip state (Day index 0-29; default day 21 -> index 20)
  const [hoveredDayIndex, setHoveredDayIndex] = useState<number>(20);
  const [isChartHovered, setIsChartHovered] = useState<boolean>(false);
  const chartSvgRef = useRef<SVGSVGElement | null>(null);

  // Table state: filters, sorting, search, selection
  const [tableSearch, setTableSearch] = useState("");
  const [tableStatus, setTableStatus] = useState<string>("All");
  const [tableDay, setTableDay] = useState<string>("All");
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [sortField, setSortField] = useState<keyof ActivityRow>("rawDate");
  const [sortAsc, setSortAsc] = useState(false);
  const [showColumnMenu, setShowColumnMenu] = useState(false);
  const [visibleColumns, setVisibleColumns] = useState({
    id: true,
    restaurant: true,
    customer: true,
    dateTime: true,
    totalItem: true,
    amount: true,
    status: true,
  });

  // Top Metrics calculation based on selected region
  const topMetrics = useMemo(() => {
    switch (region) {
      case "swat":
        return {
          places: "6,240",
          placesTrend: "+19%",
          revenue: "$54,120",
          revenueTrend: "+14%",
          customers: "78",
          customersTrend: "+24%",
          isCustomerPositive: true,
        };
      case "murree":
        return {
          places: "3,760",
          placesTrend: "+12%",
          revenue: "$33,243",
          revenueTrend: "+8%",
          customers: "42",
          customersTrend: "-18%",
          isCustomerPositive: false,
        };
      case "all":
      default:
        return {
          places: "10,000",
          placesTrend: "+17%",
          revenue: "$87,363",
          revenueTrend: "+11%",
          customers: "120",
          customersTrend: "-15%",
          isCustomerPositive: false,
        };
    }
  }, [region]);

  // Current Line Chart data
  const lineData = REGION_LINE_DATA[region];
  const gauges = MONTH_GAUGES[monthKey];
  const revData = REVENUE_DATA[revenuePeriod];

  // Helper to generate SVG path string for 30 points
  const { currentLinePath, previousLinePath, pointCoordinates } = useMemo(() => {
    const coords: { x: number; y: number; val: number; prevY: number; prevVal: number }[] = [];
    const minX = 50;
    const maxX = 660;
    const stepX = (maxX - minX) / 29; // ~21.034

    let curD = "";
    let prevD = "";

    for (let i = 0; i < 30; i++) {
      const x = minX + i * stepX;
      const curVal = lineData.current[i];
      const prevVal = lineData.previous[i];

      // Y-axis: 0 => 225, 3000 => 20
      const curY = 225 - (curVal / 3000) * 205;
      const prevY = 225 - (prevVal / 3000) * 205;

      coords.push({ x, y: curY, val: curVal, prevY, prevVal });

      if (i === 0) {
        curD = `M ${x} ${curY}`;
        prevD = `M ${x} ${prevY}`;
      } else {
        curD += ` L ${x} ${curY}`;
        prevD += ` L ${x} ${prevY}`;
      }
    }

    return {
      currentLinePath: curD,
      previousLinePath: prevD,
      pointCoordinates: coords,
    };
  }, [lineData]);

  // Mouse move handler over SVG Dual-Line chart
  function handleChartMouseMove(e: React.MouseEvent<SVGSVGElement>) {
    if (!chartSvgRef.current) return;
    const rect = chartSvgRef.current.getBoundingClientRect();
    const clientX = e.clientX - rect.left;
    const svgWidth = rect.width;
    const relX = (clientX / svgWidth) * 680;

    // Find closest day index (0 to 29)
    const minX = 50;
    const stepX = (660 - minX) / 29;
    const dayIdx = Math.max(0, Math.min(29, Math.round((relX - minX) / stepX)));
    setHoveredDayIndex(dayIdx);
    setIsChartHovered(true);
  }

  // Active tooltip coordinates
  const activeCoord = pointCoordinates[hoveredDayIndex] || pointCoordinates[20];
  const activeDayNumber = String(hoveredDayIndex + 1).padStart(2, "0");

  // Table filtering and sorting
  const filteredActivities = useMemo(() => {
    return INITIAL_ACTIVITIES.filter((row) => {
      // Search filter
      if (tableSearch.trim()) {
        const q = tableSearch.toLowerCase();
        const matches =
          row.id.toLowerCase().includes(q) ||
          row.name.toLowerCase().includes(q) ||
          row.author.toLowerCase().includes(q) ||
          row.region.toLowerCase().includes(q);
        if (!matches) return false;
      }

      // Status filter
      if (tableStatus !== "All" && row.status !== tableStatus) {
        return false;
      }

      // Day filter
      if (tableDay !== "All" && row.dayPeriod !== tableDay) {
        return false;
      }

      return true;
    }).sort((a, b) => {
      const valA = a[sortField];
      const valB = b[sortField];
      if (typeof valA === "number" && typeof valB === "number") {
        return sortAsc ? valA - valB : valB - valA;
      }
      return sortAsc
        ? String(valA).localeCompare(String(valB))
        : String(valB).localeCompare(String(valA));
    });
  }, [tableSearch, tableStatus, tableDay, sortField, sortAsc]);

  // Checkbox toggle handlers
  const allSelected =
    filteredActivities.length > 0 &&
    filteredActivities.every((r) => selectedIds.has(r.id));

  function toggleSelectAll() {
    if (allSelected) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(filteredActivities.map((r) => r.id)));
    }
  }

  function toggleRow(id: string) {
    const next = new Set(selectedIds);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setSelectedIds(next);
  }

  // Sorting handler
  function handleSort(field: keyof ActivityRow) {
    if (sortField === field) {
      setSortAsc(!sortAsc);
    } else {
      setSortField(field);
      setSortAsc(true);
    }
  }

  // Print table action
  function handlePrint() {
    window.print();
  }

  // Export CSV action
  function handleExportCsv() {
    const headers = [
      "Order ID",
      "Restaurant/Place Name",
      "Region",
      "Customer Name",
      "Date & Time",
      "Total Item",
      "Amount",
      "Status",
    ];
    const rows = filteredActivities.map((r) => [
      `"${r.id}"`,
      `"${r.name}"`,
      `"${r.region}"`,
      `"${r.author}"`,
      `"${r.date}"`,
      r.items,
      `"${r.amount.toFixed(2)}"`,
      `"${r.status}"`,
    ]);

    const csvContent = [headers.join(","), ...rows.map((row) => row.join(","))].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `unmapped_order_activities_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  return (
    <div className="space-y-6">
      {/* ========================================================================= */}
      {/* ROW 1: 3-Metric Summary + Performance Gauges                              */}
      {/* ========================================================================= */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left Card: 3 Primary Metrics */}
        <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-2xs lg:col-span-8 transition hover:shadow-xs">
          <div className="grid grid-cols-1 divide-y divide-slate-100 sm:grid-cols-3 sm:divide-y-0 sm:divide-x">
            {/* Metric 1: Total Places */}
            <div className="px-4 py-2 first:pl-0 sm:py-0">
              <p className="text-xs font-medium text-slate-500">Total Restaurant / Places</p>
              <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900">
                {topMetrics.places}
              </p>
              <div className="mt-2 inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-600">
                <span>↑</span>
                <span>{topMetrics.placesTrend} /Month</span>
              </div>
            </div>

            {/* Metric 2: Total Revenue */}
            <div className="px-4 py-2 sm:py-0">
              <p className="text-xs font-medium text-slate-500">Total Revenue</p>
              <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900">
                {topMetrics.revenue}
              </p>
              <div className="mt-2 inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-600">
                <span>↑</span>
                <span>{topMetrics.revenueTrend} /Month</span>
              </div>
            </div>

            {/* Metric 3: New Customers */}
            <div className="px-4 py-2 last:pr-0 sm:py-0">
              <p className="text-xs font-medium text-slate-500">New Customers</p>
              <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900">
                {topMetrics.customers}
              </p>
              <div
                className={`mt-2 inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                  topMetrics.isCustomerPositive
                    ? "bg-emerald-50 text-emerald-600"
                    : "bg-rose-50 text-rose-500"
                }`}
              >
                <span>{topMetrics.isCustomerPositive ? "↑" : "↓"}</span>
                <span>{topMetrics.customersTrend} /Month</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Card: Performance Gauges with Interactive Month Dropdown */}
        <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-2xs lg:col-span-4 transition hover:shadow-xs">
          <div className="flex items-center justify-between">
            <div className="flex items-baseline gap-1.5">
              <h3 className="text-sm font-bold text-slate-900">Order Performance</h3>
              <span className="text-[11px] font-normal text-slate-400">vs last month</span>
            </div>

            {/* Interactive Month Switcher */}
            <select
              value={monthKey}
              onChange={(e) => setMonthKey(e.target.value as MonthKey)}
              aria-label="Filter performance month"
              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
            >
              <option value="feb">Month: February</option>
              <option value="jan">Month: January</option>
              <option value="dec">Month: December</option>
            </select>
          </div>

          <div className="mt-4 grid grid-cols-3 gap-2">
            <AnimatedCircularGauge
              percent={gauges.completed}
              strokeColor="#10b981"
              label="Total Order Completed"
            />
            <AnimatedCircularGauge
              percent={gauges.returnReview}
              strokeColor="#f97316"
              label="Total Delivery Return"
            />
            <AnimatedCircularGauge
              percent={gauges.cancelHazard}
              strokeColor="#f43f5e"
              label="Total Delivery Cancel"
            />
          </div>
        </div>
      </div>

      {/* ========================================================================= */}
      {/* ROW 2: Order Analytics Line Chart + Revenue Profile Area Curve            */}
      {/* ========================================================================= */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left Card: Order Analytics with Interactive Tooltip Scrubbing */}
        <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-2xs lg:col-span-8">
          {/* Header Controls: Vendor, Status, Timeframe */}
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="text-base font-bold text-slate-900">Order Analytics</h3>

            <div className="flex flex-wrap items-center gap-2">
              {/* Region / Vendor Dropdown */}
              <select
                value={region}
                onChange={(e) => setRegion(e.target.value as RegionKey)}
                aria-label="Select region or vendor"
                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
              >
                <option value="all">Vendor: All Vendor</option>
                <option value="swat">Vendor: Swat Valley</option>
                <option value="murree">Vendor: Murree & Galiyat</option>
              </select>

              {/* Status Dropdown */}
              <select
                value={tripStatus}
                onChange={(e) => setTripStatus(e.target.value as StatusKey)}
                aria-label="Filter status"
                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
              >
                <option value="completed">Status: Completed</option>
                <option value="generated">Status: Generated</option>
                <option value="all">Status: All Statuses</option>
              </select>

              {/* Timeframe Dropdown */}
              <select
                value={timeframe}
                onChange={(e) => setTimeframe(e.target.value as TimeframeKey)}
                aria-label="Filter timeframe"
                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
              >
                <option value="monthly">Monthly</option>
                <option value="weekly">Weekly</option>
              </select>
            </div>
          </div>

          {/* Metric Subheader & Legend */}
          <div className="mt-4 flex flex-wrap items-end justify-between gap-4">
            <div>
              <div className="flex items-center gap-3">
                <span className="text-3xl font-extrabold tracking-tight text-slate-900">
                  {lineData.total}
                </span>
                <div className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-600">
                  <span>↑</span>
                  <span>{lineData.trend} /Month</span>
                </div>
              </div>
              <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                <span>{lineData.subtext}</span>
              </p>
            </div>

            {/* Legend matching screenshot */}
            <div className="flex items-center gap-4 text-xs font-medium text-slate-500">
              <div className="flex items-center gap-1.5 cursor-pointer select-none">
                <span className="h-2.5 w-2.5 rounded-full bg-slate-400" />
                <span>January</span>
              </div>
              <div className="flex items-center gap-1.5 cursor-pointer select-none">
                <span className="h-2.5 w-2.5 rounded-full bg-slate-900" />
                <span>February</span>
              </div>
            </div>
          </div>

          {/* SVG Dual-Line Chart with Live Mouse Scrubbing & Dynamic Tooltips */}
          <div className="relative mt-6 w-full overflow-x-auto select-none">
            <svg
              ref={chartSvgRef}
              onMouseMove={handleChartMouseMove}
              onMouseLeave={() => setIsChartHovered(false)}
              className="h-64 w-full min-w-[580px] cursor-crosshair"
              viewBox="0 0 680 250"
              fill="none"
              preserveAspectRatio="none"
            >
              {/* Y-Axis Gridlines & Labels */}
              <g className="text-[10px] font-medium text-slate-400">
                <line x1="45" y1="20" x2="670" y2="20" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="24" textAnchor="end" fill="#94a3b8">3,000</text>

                <line x1="45" y1="55" x2="670" y2="55" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="59" textAnchor="end" fill="#94a3b8">2,500</text>

                <line x1="45" y1="90" x2="670" y2="90" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="94" textAnchor="end" fill="#94a3b8">2,000</text>

                <line x1="45" y1="125" x2="670" y2="125" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="129" textAnchor="end" fill="#94a3b8">1,500</text>

                <line x1="45" y1="160" x2="670" y2="160" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="164" textAnchor="end" fill="#94a3b8">1,000</text>

                <line x1="45" y1="195" x2="670" y2="195" stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x="35" y="199" textAnchor="end" fill="#94a3b8">500</text>

                <line x1="45" y1="225" x2="670" y2="225" stroke="#e2e8f0" />
                <text x="35" y="228" textAnchor="end" fill="#94a3b8">0</text>
              </g>

              {/* Previous Month (Dotted Gray - January) */}
              <path
                d={previousLinePath}
                fill="none"
                stroke="#cbd5e1"
                strokeWidth="1.8"
                strokeDasharray="4 3"
              />

              {/* Current Month (Solid Dark Slate - February) */}
              <path
                d={currentLinePath}
                fill="none"
                stroke="#0f172a"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />

              {/* Active Scrubber Guide Line */}
              <line
                x1={activeCoord.x}
                y1="20"
                x2={activeCoord.x}
                y2="225"
                stroke="#0f172a"
                strokeWidth="1.2"
                strokeDasharray="2 2"
                className="transition-all duration-100"
              />

              {/* Active Tooltip Card 1: February Top Black Card */}
              <g
                transform={`translate(${Math.min(560, Math.max(70, activeCoord.x))}, ${Math.max(35, activeCoord.y)})`}
                className="transition-all duration-150 ease-out"
              >
                <rect
                  x="-50"
                  y="-32"
                  width="105"
                  height="34"
                  rx="6"
                  fill="#0f172a"
                  className="drop-shadow-md"
                />
                <text x="2" y="-20" textAnchor="middle" fill="#94a3b8" className="text-[9px] font-medium">
                  {`Feb ${activeDayNumber}, 2026 12:00`}
                </text>
                <text x="2" y="-6" textAnchor="middle" fill="#ffffff" className="text-[11px] font-bold">
                  {activeCoord.val.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </text>
                {/* Pointer dot */}
                <circle cx="2" cy="0" r="3.5" fill="#0f172a" stroke="#ffffff" strokeWidth="1.5" />
              </g>

              {/* Active Tooltip Card 2: January Bottom Gray Card */}
              <g
                transform={`translate(${Math.min(560, Math.max(70, activeCoord.x))}, ${Math.min(185, Math.max(120, activeCoord.prevY))})`}
                className="transition-all duration-150 ease-out"
              >
                <rect
                  x="-50"
                  y="-2"
                  width="105"
                  height="34"
                  rx="6"
                  fill="#94a3b8"
                  className="drop-shadow-xs"
                />
                <text x="2" y="10" textAnchor="middle" fill="#f8fafc" className="text-[9px] font-medium">
                  {`Jan ${activeDayNumber}, 2026 12:00`}
                </text>
                <text x="2" y="24" textAnchor="middle" fill="#ffffff" className="text-[11px] font-bold">
                  {activeCoord.prevVal.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </text>
                {/* Pointer dot */}
                <circle cx="2" cy="0" r="3" fill="#94a3b8" stroke="#ffffff" strokeWidth="1" />
              </g>

              {/* X-Axis Day Numbers */}
              <g className="text-[10px] font-medium" fill="#94a3b8">
                <text x="50" y="244" textAnchor="middle">01</text>
                <text x="115" y="244" textAnchor="middle">03</text>
                <text x="175" y="244" textAnchor="middle">06</text>
                <text x="235" y="244" textAnchor="middle">09</text>
                <text x="295" y="244" textAnchor="middle">12</text>
                <text x="355" y="244" textAnchor="middle">15</text>
                <text x="415" y="244" textAnchor="middle">18</text>
                <text x="480" y="244" textAnchor="middle">21</text>
                <text x="540" y="244" textAnchor="middle">24</text>
                <text x="600" y="244" textAnchor="middle">27</text>
                <text x="660" y="244" textAnchor="middle">30</text>
              </g>
            </svg>

            {isChartHovered && (
              <p className="mt-1 text-center text-[11px] font-medium text-slate-400">
                Hovering Day {activeDayNumber} · Click to lock position
              </p>
            )}
          </div>
        </div>

        {/* Right Card: Revenue Profile Curved Area Chart */}
        <div className="relative overflow-hidden rounded-2xl border border-slate-100 bg-white p-6 shadow-2xs lg:col-span-4 transition hover:shadow-xs">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-900">Revenue Profile</h3>
            <select
              value={revenuePeriod}
              onChange={(e) => setRevenuePeriod(e.target.value as "monthly" | "quarterly")}
              aria-label="Filter revenue period"
              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
            >
              <option value="monthly">Monthly</option>
              <option value="quarterly">Quarterly</option>
            </select>
          </div>

          <div className="mt-4">
            <div className="flex items-center gap-3">
              <span className="text-3xl font-extrabold tracking-tight text-slate-900">
                {revData.amount}
              </span>
              <div className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-600">
                <span>↑</span>
                <span>{revData.trend} /Month</span>
              </div>
            </div>
            <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
              <span>{revData.subtext}</span>
            </p>
          </div>

          {/* SVG Smooth Exponential Area Curve */}
          <div className="relative mt-6 w-full">
            <svg
              className="h-56 w-full"
              viewBox="0 0 320 200"
              fill="none"
              preserveAspectRatio="none"
            >
              <defs>
                <linearGradient id="revenueGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#4338ca" stopOpacity="0.9" />
                  <stop offset="45%" stopColor="#6366f1" stopOpacity="0.6" />
                  <stop offset="90%" stopColor="#e0e7ff" stopOpacity="0.25" />
                  <stop offset="100%" stopColor="#ffffff" stopOpacity="0.0" />
                </linearGradient>
              </defs>

              {/* Y-Ticks */}
              <g className="text-[9px] font-medium" fill="#94a3b8">
                <text x="25" y="20" textAnchor="end">50k</text>
                <text x="25" y="55" textAnchor="end">40k</text>
                <text x="25" y="90" textAnchor="end">30k</text>
                <text x="25" y="125" textAnchor="end">20k</text>
                <text x="25" y="160" textAnchor="end">10k</text>
                <text x="25" y="190" textAnchor="end">0</text>
              </g>

              {/* Baseline */}
              <line x1="35" y1="190" x2="315" y2="190" stroke="#f1f5f9" />

              {/* Smooth exponential wave */}
              <path
                d="M 40 190 Q 120 188, 170 175 T 250 115 T 315 25 L 315 190 Z"
                fill="url(#revenueGradient)"
                className="transition-all duration-500 ease-out"
              />
              <path
                d="M 40 190 Q 120 188, 170 175 T 250 115 T 315 25"
                fill="none"
                stroke="#4f46e5"
                strokeWidth="2.5"
                strokeLinecap="round"
              />

              {/* Interactive Data Dots on Area Curve */}
              {revData.points.map((pt, i) => (
                <g key={i} className="group cursor-pointer">
                  <circle
                    cx={pt.x}
                    cy={pt.y}
                    r="4"
                    fill="#4338ca"
                    stroke="#ffffff"
                    strokeWidth="2"
                    className="transition hover:scale-150"
                  />
                  <title>{`${pt.label}: $${pt.val.toLocaleString()}`}</title>
                </g>
              ))}

              {/* X-Ticks */}
              <g className="text-[9px] font-medium" fill="#94a3b8">
                {revData.points.map((pt, i) => (
                  <text key={i} x={pt.x} y="200" textAnchor="middle">
                    {pt.label}
                  </text>
                ))}
              </g>
            </svg>
          </div>
        </div>
      </div>

      {/* ========================================================================= */}
      {/* ROW 3: Order Activities / Verification Queue Table (Full Width Card)      */}
      {/* ========================================================================= */}
      <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-2xs">
        {/* Table Header Controls */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h3 className="text-base font-bold text-slate-900">Order Activities</h3>
            <p className="mt-0.5 text-xs text-slate-400">
              Keep track of recent order activities ({filteredActivities.length} total)
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {/* Live Search inside Table */}
            <div className="relative">
              <input
                type="text"
                value={tableSearch}
                onChange={(e) => setTableSearch(e.target.value)}
                placeholder="Search orders..."
                className="w-40 sm:w-48 rounded-lg border border-slate-200 bg-slate-50/50 py-1.5 pl-8 pr-3 text-xs font-medium text-slate-700 placeholder:text-slate-400 transition hover:border-slate-300 focus:border-slate-500 focus:bg-white focus:outline-none"
              />
              <svg
                className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400"
                fill="none"
                viewBox="0 0 24 24"
                strokeWidth="2"
                stroke="currentColor"
              >
                <path strokeLinecap="round" strokeLinejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
              </svg>
              {tableSearch && (
                <button
                  onClick={() => setTableSearch("")}
                  className="absolute right-2 top-2 text-xs text-slate-400 hover:text-slate-600"
                >
                  ✕
                </button>
              )}
            </div>

            {/* Status Dropdown Filter */}
            <select
              value={tableStatus}
              onChange={(e) => setTableStatus(e.target.value)}
              aria-label="Filter by order status"
              className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
            >
              <option value="All">Status: All Statuses</option>
              <option value="Delivered">Status: Delivered</option>
              <option value="Under Review">Status: Under Review</option>
            </select>

            {/* Days Dropdown Filter */}
            <select
              value={tableDay}
              onChange={(e) => setTableDay(e.target.value)}
              aria-label="Filter by day period"
              className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 shadow-2xs hover:bg-slate-50 focus:border-slate-400 focus:outline-none cursor-pointer"
            >
              <option value="All">Days: All Days</option>
              <option value="Today">Days: Today</option>
              <option value="This Week">Days: This Week</option>
              <option value="This Month">Days: This Month</option>
            </select>

            {/* Print Button (Invokes window.print) */}
            <button
              type="button"
              onClick={handlePrint}
              title="Print table"
              className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 shadow-2xs transition hover:bg-slate-50 hover:text-slate-800 active:scale-95"
            >
              <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.8" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" d="M6.72 13.829c-.24-1.076-.672-2.83-1.02-4.043M17.28 13.829c.24-1.076.672-2.83 1.02-4.043M6.72 13.829H17.28M6.72 13.829l1.83 6.425a1.125 1.125 0 0 0 1.08.816h4.74a1.125 1.125 0 0 0 1.08-.816l1.83-6.425M6 6.75h12M7.5 3.75h9a1.5 1.5 0 0 1 1.5 1.5v3.75h-12V5.25a1.5 1.5 0 0 1 1.5-1.5Z" />
              </svg>
            </button>

            {/* Column Layout Menu Toggle */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setShowColumnMenu(!showColumnMenu)}
                title="Toggle columns"
                className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 shadow-2xs transition hover:bg-slate-50 hover:text-slate-800 active:scale-95"
              >
                <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.8" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 4.5v15m6-15v15m-10.875 0h15.75c.621 0 1.125-.504 1.125-1.125V5.625c0-.621-.504-1.125-1.125-1.125H4.125C3.504 4.5 3 5.004 3 5.625v12.75c0 .621.504 1.125 1.125 1.125Z" />
                </svg>
              </button>

              {showColumnMenu && (
                <div className="absolute right-0 top-10 z-30 w-44 rounded-xl border border-slate-200 bg-white p-3 shadow-lg">
                  <p className="mb-2 text-xs font-bold text-slate-900">Show Columns</p>
                  <label className="flex items-center gap-2 text-xs text-slate-700 py-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={visibleColumns.id}
                      onChange={(e) => setVisibleColumns({ ...visibleColumns, id: e.target.checked })}
                    />
                    Order ID
                  </label>
                  <label className="flex items-center gap-2 text-xs text-slate-700 py-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={visibleColumns.restaurant}
                      onChange={(e) => setVisibleColumns({ ...visibleColumns, restaurant: e.target.checked })}
                    />
                    Restaurant Name
                  </label>
                  <label className="flex items-center gap-2 text-xs text-slate-700 py-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={visibleColumns.customer}
                      onChange={(e) => setVisibleColumns({ ...visibleColumns, customer: e.target.checked })}
                    />
                    Customer Name
                  </label>
                  <label className="flex items-center gap-2 text-xs text-slate-700 py-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={visibleColumns.dateTime}
                      onChange={(e) => setVisibleColumns({ ...visibleColumns, dateTime: e.target.checked })}
                    />
                    Date & Time
                  </label>
                  <label className="flex items-center gap-2 text-xs text-slate-700 py-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={visibleColumns.amount}
                      onChange={(e) => setVisibleColumns({ ...visibleColumns, amount: e.target.checked })}
                    />
                    Amount
                  </label>
                </div>
              )}
            </div>

            {/* Download / Export CSV Button */}
            <button
              type="button"
              onClick={handleExportCsv}
              title="Export CSV report"
              className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 shadow-2xs transition hover:bg-slate-50 hover:text-slate-800 active:scale-95"
            >
              <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="1.8" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3" />
              </svg>
            </button>
          </div>
        </div>

        {/* Selected rows banner */}
        {selectedIds.size > 0 && (
          <div className="mt-4 flex items-center justify-between rounded-xl bg-slate-900 px-4 py-2.5 text-xs text-white">
            <span className="font-semibold">{selectedIds.size} order(s) selected</span>
            <div className="flex items-center gap-2">
              <button
                onClick={handleExportCsv}
                className="rounded-lg bg-white/20 px-2.5 py-1 font-semibold hover:bg-white/30"
              >
                Export Selected
              </button>
              <button
                onClick={() => setSelectedIds(new Set())}
                className="rounded-lg bg-white/10 px-2.5 py-1 hover:bg-white/20"
              >
                Deselect
              </button>
            </div>
          </div>
        )}

        {/* Table Content */}
        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-100 text-slate-400">
                <th className="py-3 pr-2 pl-1 w-6">
                  <input
                    type="checkbox"
                    checked={allSelected}
                    onChange={toggleSelectAll}
                    aria-label="Select all rows"
                    className="h-3.5 w-3.5 rounded-sm border-slate-300 text-emerald-600 focus:ring-emerald-500 cursor-pointer"
                  />
                </th>

                {visibleColumns.id && (
                  <th
                    onClick={() => handleSort("id")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Order ID</span>
                      <span className="text-[10px]">{sortField === "id" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.restaurant && (
                  <th
                    onClick={() => handleSort("name")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Restaurant Name</span>
                      <span className="text-[10px]">{sortField === "name" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.customer && (
                  <th
                    onClick={() => handleSort("author")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Customer Name</span>
                      <span className="text-[10px]">{sortField === "author" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.dateTime && (
                  <th
                    onClick={() => handleSort("rawDate")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Date & Time</span>
                      <span className="text-[10px]">{sortField === "rawDate" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.totalItem && (
                  <th
                    onClick={() => handleSort("items")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Total Item</span>
                      <span className="text-[10px]">{sortField === "items" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.amount && (
                  <th
                    onClick={() => handleSort("amount")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Amount</span>
                      <span className="text-[10px]">{sortField === "amount" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}

                {visibleColumns.status && (
                  <th
                    onClick={() => handleSort("status")}
                    className="py-3 px-3 font-semibold cursor-pointer select-none hover:text-slate-700"
                  >
                    <div className="flex items-center gap-1">
                      <span>Status</span>
                      <span className="text-[10px]">{sortField === "status" ? (sortAsc ? "▲" : "▼") : "⇅"}</span>
                    </div>
                  </th>
                )}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50 font-medium text-slate-700">
              {filteredActivities.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-8 text-center text-xs text-slate-400">
                    No matching order activities found. Try adjusting your search or filters.
                  </td>
                </tr>
              ) : (
                filteredActivities.map((row) => (
                  <tr
                    key={row.id}
                    className={`transition hover:bg-slate-50/80 ${selectedIds.has(row.id) ? "bg-slate-50" : ""}`}
                  >
                    <td className="py-3.5 pr-2 pl-1">
                      <input
                        type="checkbox"
                        checked={selectedIds.has(row.id)}
                        onChange={() => toggleRow(row.id)}
                        aria-label={`Select row ${row.id}`}
                        className="h-3.5 w-3.5 rounded-sm border-slate-300 text-emerald-600 focus:ring-emerald-500 cursor-pointer"
                      />
                    </td>

                    {visibleColumns.id && (
                      <td className="py-3.5 px-3 font-semibold text-slate-900">
                        <Link href="/candidates" className="hover:text-emerald-700 hover:underline">
                          {row.id}
                        </Link>
                      </td>
                    )}

                    {visibleColumns.restaurant && (
                      <td className="py-3.5 px-3 text-slate-800">
                        <div>
                          <p className="font-semibold text-slate-900">{row.name}</p>
                          <p className="text-[10px] text-slate-400">{row.region}</p>
                        </div>
                      </td>
                    )}

                    {visibleColumns.customer && (
                      <td className="py-3.5 px-3 text-slate-700">{row.author}</td>
                    )}

                    {visibleColumns.dateTime && (
                      <td className="py-3.5 px-3 text-slate-500">{row.date}</td>
                    )}

                    {visibleColumns.totalItem && (
                      <td className="py-3.5 px-3 text-slate-600 tabular-nums">
                        {row.items.toLocaleString()} pts
                      </td>
                    )}

                    {visibleColumns.amount && (
                      <td className="py-3.5 px-3 font-semibold text-slate-900 tabular-nums">
                        ${row.amount.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                      </td>
                    )}

                    {visibleColumns.status && (
                      <td className="py-3.5 px-3">
                        <span
                          className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                            row.status === "Delivered"
                              ? "bg-emerald-50 text-emerald-600"
                              : "bg-amber-50 text-amber-700"
                          }`}
                        >
                          {row.status}
                        </span>
                      </td>
                    )}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

