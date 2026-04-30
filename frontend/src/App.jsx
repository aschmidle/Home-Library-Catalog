import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout.jsx';
import ProtectedRoute from './auth/ProtectedRoute.jsx';
import Login from './pages/Login.jsx';
import Browse from './pages/Browse.jsx';
import BookDetail from './pages/BookDetail.jsx';
import MyLoans from './pages/MyLoans.jsx';
import AdminAddBook from './pages/AdminAddBook.jsx';
import AdminLoans from './pages/AdminLoans.jsx';
import AdminPatrons from './pages/AdminPatrons.jsx';

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={<ProtectedRoute><Layout><Browse /></Layout></ProtectedRoute>}
      />
      <Route
        path="/books/:id"
        element={<ProtectedRoute><Layout><BookDetail /></Layout></ProtectedRoute>}
      />
      <Route
        path="/loans"
        element={<ProtectedRoute><Layout><MyLoans /></Layout></ProtectedRoute>}
      />
      <Route
        path="/admin/add"
        element={<ProtectedRoute requireAdmin><Layout><AdminAddBook /></Layout></ProtectedRoute>}
      />
      <Route
        path="/admin/loans"
        element={<ProtectedRoute requireAdmin><Layout><AdminLoans /></Layout></ProtectedRoute>}
      />
      <Route
        path="/admin/patrons"
        element={<ProtectedRoute requireAdmin><Layout><AdminPatrons /></Layout></ProtectedRoute>}
      />
    </Routes>
  );
}
