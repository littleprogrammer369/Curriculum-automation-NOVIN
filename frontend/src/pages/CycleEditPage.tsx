/**
 * Cycle edit and archive page.
 * Admin-only: edit cycle details, archive cycle.
 */
import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { AppShell } from "../layouts/AppShell";
import { Cycles } from "../lib/client";
import { useQuery, detailMessage } from "../lib/useQuery";
import { api, ApiError } from "../lib/api";
import { Card, Loading, ErrorState, Alert, InputField } from "../components/ui";
import { ConfirmDialog } from "../components/ConfirmDialog";

export function CycleEditPage() {
  const { cycleId } = useParams();
  const navigate = useNavigate();
  const id = Number(cycleId);

  const cycleQ = useQuery(() => Cycles.get(id), [id]);
  
  const [name, setName] = useState("");
  const [term, setTerm] = useState("");
  const [startDate, setStartDate] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [confirmArchive, setConfirmArchive] = useState(false);

  // Initialize the form when the cycle loads — safe effect (no render-phase setState).
  useEffect(() => {
    if (cycleQ.data) {
      setName(cycleQ.data.name);
      setTerm(cycleQ.data.term || "");
      setStartDate(cycleQ.data.start_date?.split("T")[0] || "");
    }
  }, [cycleQ.data]);

  if (cycleQ.loading) {
    return <AppShell title="ویرایش چرخه"><Loading /></AppShell>;
  }

  if (cycleQ.error || !cycleQ.data) {
    return <AppShell title="ویرایش چرخه"><ErrorState message={cycleQ.error ?? "چرخه یافت نشد"} onRetry={cycleQ.reload} /></AppShell>;
  }

  const handleUpdate = async () => {
    setLoading(true);
    setError(null);
    setSuccess(false);
    
    try {
      await api(`/phase2/cycles/${id}`, {
        method: "PUT",
        body: {
          name,
          term: term || null,
          start_date: startDate ? new Date(startDate).toISOString() : null,
        },
      });

      setSuccess(true);
      setTimeout(() => navigate(`/cycles/${id}`), 1500);
    } catch (err) {
      setError(err instanceof ApiError ? detailMessage(err) : err instanceof Error ? err.message : "خطای نامشخص");
    } finally {
      setLoading(false);
    }
  };

  const handleArchive = async () => {
    setConfirmArchive(false);
    setLoading(true);
    setError(null);

    try {
      await api(`/phase2/cycles/${id}/archive`, { method: "POST" });

      navigate("/cycles");
    } catch (err) {
      setError(err instanceof ApiError ? detailMessage(err) : err instanceof Error ? err.message : "خطای نامشخص");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell title={`ویرایش چرخه: ${name}`}>
      <div className="mt-2">
        {error && <Alert kind="error">{error}</Alert>}
        {success && <Alert kind="ok">چرخه با موفقیت بروزرسانی شد.</Alert>}

        <Card title="جزئیات چرخه">
          <InputField
            label="نام چرخه"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="نام چرخه"
          />
          <InputField
            label="ترم"
            type="text"
            value={term}
            onChange={(e) => setTerm(e.target.value)}
            placeholder="مثال: ۱۴۰۳-بهار"
          />
          <InputField
            label="تاریخ آغاز"
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />

          <div className="row row-end mt-2" style={{ gap: 8 }}>
            <button
              className="btn btn--ghost"
              onClick={() => navigate(`/cycles/${id}`)}
              disabled={loading}
            >
              انصراف
            </button>
            <button
              className="btn btn--teal"
              onClick={handleUpdate}
              disabled={loading || !name.trim()}
            >
              {loading ? "درحال ذخیره..." : "ذخیره تغییرات"}
            </button>
          </div>
        </Card>

        <Card title="مدیریت پیشرفته">
          <p className="small muted">بایگانی این چرخه را انجام دهید تا دیگر برای انتخاب در دستگاه‌ها در دسترس نباشد.</p>
          <div className="mt-2">
            <button
              className="btn btn--danger"
              onClick={() => setConfirmArchive(true)}
              disabled={loading}
            >
              {loading ? "درحال پردازش..." : "بایگانی چرخه"}
            </button>
          </div>
        </Card>

        <ConfirmDialog
          open={confirmArchive}
          title="بایگانی چرخه"
          tone="danger"
          confirmLabel="بله، بایگانی شود"
          cancelLabel="انصراف"
          message={
            <>با بایگانی، چرخهٔ «{name || "نامشخص"}» دیگر برای انتخاب در دستگاه‌ها در دسترس نخواهد بود و این کار قابل بازگشت نیست.</>
          }
          onConfirm={handleArchive}
          onCancel={() => setConfirmArchive(false)}
        />
      </div>
    </AppShell>
  );
}
