import { useState } from 'react';

function SignIn() {
  const [role, setRole] = useState('student');
  const [form, setForm] = useState({ email: '', password: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);
    const res = await fetch('http://localhost:5002/signin', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...form, role }),
    });
    const data = await res.json();
    setLoading(false);
    if (data.success) {
      setError('');
      setMessage('Account signed in successfully. Welcome, ' + data.name + '!');
    } else {
      setError(data.error || 'Sign in failed');
      setMessage('');
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-blue-50">
      <form
        className="max-w-md w-full p-8 bg-white rounded shadow-lg"
        onSubmit={handleSubmit}
      >
        <h2 className="text-3xl font-bold mb-2" style={{ color: '#27272a' }}>
          Welcome Back to Study_Buddy!
        </h2>
        <p className="mb-6 text-gray-600">
          Sign in to continue your learning journey.
        </p>
        <div className="mb-4 flex gap-4 justify-center">
          <button
            type="button"
            className={`px-4 py-2 rounded font-semibold transition`}
            style={{
              backgroundColor: role === 'student' ? '#27272a' : '#f3f4f6',
              color: role === 'student' ? '#fff' : '#27272a',
            }}
            onClick={() => setRole('student')}
          >
            👨‍🎓 Student
          </button>
          <button
            type="button"
            className={`px-4 py-2 rounded font-semibold transition`}
            style={{
              backgroundColor: role === 'teacher' ? '#27272a' : '#f3f4f6',
              color: role === 'teacher' ? '#fff' : '#27272a',
            }}
            onClick={() => setRole('teacher')}
          >
            👩‍🏫 Teacher
          </button>
        </div>
        <label className="block mb-2 font-medium">Email</label>
        <input
          name="email"
          type="email"
          placeholder="Enter your email"
          required
          className="w-full p-2 mb-4 border rounded"
          onChange={handleChange}
        />
        <label className="block mb-2 font-medium">Password</label>
        <div className="relative mb-4">
          <input
            name="password"
            type={showPassword ? 'text' : 'password'}
            placeholder="Enter your password"
            required
            className="w-full p-2 border rounded"
            onChange={handleChange}
          />
          <span
            className="absolute right-3 top-2 cursor-pointer text-gray-500"
            onClick={() => setShowPassword(!showPassword)}
          >
            {showPassword ? '🙈' : '👁️'}
          </span>
        </div>
        <div className="flex items-center mb-4">
          <input type="checkbox" id="remember" className="mr-2" />
          <label htmlFor="remember" className="text-sm">
            Remember me
          </label>
        </div>
        <a href="#" className="text-sm  mb-4 block">
          Forgot password?
        </a>
        {error && <div className="mb-4 text-red-600">{error}</div>}
        {message && <div className="mb-4 text-green-600">{message}</div>}
        <button
          type="submit"
          className="w-full py-2 rounded font-semibold transition"
          style={{ backgroundColor: '#27272a', color: '#fff' }}
          disabled={loading}
        >
          {loading ? 'Signing in...' : 'Sign In'}
        </button>
        <div className="mt-6 text-center">
          <span>Don’t have an account? </span>
          <a href="/signup" style={{ color: '#27272a', fontWeight: 'bold' }}>
            Sign Up
          </a>
        </div>
      </form>
    </div>
  );
}

export default SignIn;
