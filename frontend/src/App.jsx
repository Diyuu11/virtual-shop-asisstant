import React, { useEffect, useState } from "react";
import { api } from "./api";

export default function App() {
  const [summary, setSummary] = useState(null);
  const [products, setProducts] = useState([]);

  useEffect(() => {
    api.get("/dashboard/summary?shop_id=1").then(res => setSummary(res.data));
    api.get("/products?shop_id=1").then(res => setProducts(res.data.items));
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">Shopkeeper Dashboard</h1>

        <div className="grid grid-cols-2 gap-4">
          <Card title="Total Orders" value={summary?.orders ?? 0} />
          <Card title="Paid Total (KES)" value={summary?.paid_total ?? 0} />
        </div>

        <div className="bg-white rounded-xl shadow p-4">
          <h2 className="text-lg font-semibold mb-2">Products</h2>
          <ul className="divide-y">
            {products.map(p => (
              <li key={p.id} className="py-2 flex justify-between">
                <span>{p.name}</span>
                <span className="font-medium">KSh {p.price}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

function Card({ title, value }) {
  return (
    <div className="bg-white rounded-xl shadow p-4">
      <div className="text-sm text-gray-500">{title}</div>
      <div className="text-2xl font-semibold">{value}</div>
    </div>
  );
}
