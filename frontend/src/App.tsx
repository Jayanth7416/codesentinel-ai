import { Routes, Route } from 'react-router-dom';
import { Layout, ToastProvider } from './components';
import { Dashboard, NewReview, ReviewDetail, History } from './pages';

function App() {
  return (
    <ToastProvider>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="review/new" element={<NewReview />} />
          <Route path="review/:id" element={<ReviewDetail />} />
          <Route path="history" element={<History />} />
        </Route>
      </Routes>
    </ToastProvider>
  );
}

export default App;
