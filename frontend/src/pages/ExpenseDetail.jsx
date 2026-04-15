import { useParams } from "react-router-dom";

export default function ExpenseDetail() {
  const { id } = useParams();
  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">지출 상세</h1>
      <p className="text-gray-500">ID: {id} — 구현 예정</p>
    </div>
  );
}
