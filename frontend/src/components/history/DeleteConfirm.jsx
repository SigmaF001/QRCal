export default function DeleteConfirm({ onConfirm, onCancel, busy = false }) {
  return (
    <div className="delete-confirm" role="group" aria-label="ยืนยันการลบ">
      <span>ยืนยันการลบ?</span>
      <button type="button" className="btn btn-outline btn-small" onClick={onCancel} disabled={busy}>
        ยกเลิก
      </button>
      <button
        type="button"
        className="btn btn-danger btn-small"
        onClick={onConfirm}
        disabled={busy}
        aria-label="ลบรายการนี้"
      >
        ลบ
      </button>
    </div>
  )
}
