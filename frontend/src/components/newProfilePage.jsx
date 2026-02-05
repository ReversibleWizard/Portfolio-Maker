import React, { useState } from 'react';
import { Menu, X, Upload, Github, Linkedin, Code, ChevronDown, Sparkles, User, Settings } from 'lucide-react';

const newProfilePage = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);
  const [resumeFile, setResumeFile] = useState(null);
  const [socialLinks, setSocialLinks] = useState({
    github: '',
    linkedin: '',
    leetcode: ''
  });
  const [additionalInfo, setAdditionalInfo] = useState('');

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
      setResumeFile(file);
    } else {
      alert('Please upload a PDF file');
    }
  };

  const handleSocialLinkChange = (platform, value) => {
    setSocialLinks(prev => ({
      ...prev,
      [platform]: value
    }));
  };

  const handleGenerate = () => {
    console.log('Generating portfolio...', {
      resume: resumeFile,
      socialLinks,
      additionalInfo
    });
    // Portfolio generation logic will go here
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex">
      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Mobile overlay */}
        {sidebarOpen && (
          <div 
            className="lg:hidden fixed inset-0 bg-black/50 z-10"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Overlay to close profile dropdown */}
        {profileDropdownOpen && (
          <div 
            className="fixed inset-0 z-20"
            onClick={() => setProfileDropdownOpen(false)}
          />
        )}

        {/* Header for mobile */}
        <div className="lg:hidden p-4 bg-slate-800/50 backdrop-blur-sm border-b border-slate-700/50 flex items-center justify-between">
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Sparkles className="h-6 w-6 text-purple-400" />
            Portfolio Maker
          </h1>
          <div className="flex items-center gap-3">
            {/* Profile Dropdown */}
            <div className="relative">
              <button 
                onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
                className="w-10 h-10 bg-gradient-to-r from-purple-600 to-pink-600 rounded-full flex items-center justify-center hover:from-purple-700 hover:to-pink-700 transition-all focus:ring-2 focus:ring-purple-500/50"
              >
                <User className="h-5 w-5 text-white" />
              </button>
              
              {profileDropdownOpen && (
                <div className="absolute right-0 mt-2 w-48 bg-slate-800/95 backdrop-blur-sm border border-slate-700/50 rounded-lg shadow-xl z-30">
                  <div className="py-2">
                    <button 
                      className="w-full px-4 py-2 text-left text-gray-300 hover:bg-slate-700/50 transition-colors flex items-center gap-3"
                      onClick={() => setProfileDropdownOpen(false)}
                    >
                      <User className="h-4 w-4" />
                      Profile
                    </button>
                    <button 
                      className="w-full px-4 py-2 text-left text-gray-300 hover:bg-slate-700/50 transition-colors flex items-center gap-3"
                      onClick={() => setProfileDropdownOpen(false)}
                    >
                      <Settings className="h-4 w-4" />
                      Settings
                    </button>
                  </div>
                </div>
              )}
            </div>
            
            <button 
              onClick={() => setSidebarOpen(true)}
              className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors text-gray-300"
            >
              <Menu className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Form Content */}
        <div className="flex-1 p-4 lg:p-8 overflow-y-auto">
          <div className="max-w-2xl mx-auto space-y-8">
            <div className="text-center mb-8">
              <h1 className="text-3xl lg:text-4xl font-bold text-white mb-4">
                Create Your Portfolio
              </h1>
              <p className="text-gray-400 text-lg">
                Upload your resume and let us build a stunning portfolio for you
              </p>
            </div>

            {/* Resume Upload */}
            <div className="space-y-4">
              <label className="block text-sm font-semibold text-gray-300 uppercase tracking-wider">
                Upload Resume (PDF)
              </label>
              <div className="relative">
                <input
                  type="file"
                  accept=".pdf"
                  onChange={handleFileUpload}
                  className="hidden"
                  id="resume-upload"
                />
                <label
                  htmlFor="resume-upload"
                  className="flex items-center justify-center gap-3 p-6 border-2 border-dashed border-slate-600 rounded-xl hover:border-purple-500 transition-colors cursor-pointer bg-slate-800/30"
                >
                  <Upload className="h-8 w-8 text-purple-400" />
                  <div className="text-center">
                    <p className="text-gray-300 font-medium">
                      {resumeFile ? resumeFile.name : 'Click to upload your resume'}
                    </p>
                    <p className="text-gray-500 text-sm mt-1">PDF files only</p>
                  </div>
                </label>
              </div>
            </div>

            {/* Social Links */}
            <div className="space-y-4">
              <label className="block text-sm font-semibold text-gray-300 uppercase tracking-wider">
                Social Links
              </label>
              <div className="space-y-4">
                <div className="relative">
                  <Github className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    type="url"
                    placeholder="GitHub Profile URL"
                    value={socialLinks.github}
                    onChange={(e) => handleSocialLinkChange('github', e.target.value)}
                    className="w-full pl-12 pr-4 py-3 bg-slate-800/50 border border-slate-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
                  />
                </div>
                <div className="relative">
                  <Linkedin className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    type="url"
                    placeholder="LinkedIn Profile URL"
                    value={socialLinks.linkedin}
                    onChange={(e) => handleSocialLinkChange('linkedin', e.target.value)}
                    className="w-full pl-12 pr-4 py-3 bg-slate-800/50 border border-slate-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
                  />
                </div>
                <div className="relative">
                  <Code className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                  <input
                    type="url"
                    placeholder="LeetCode Profile URL"
                    value={socialLinks.leetcode}
                    onChange={(e) => handleSocialLinkChange('leetcode', e.target.value)}
                    className="w-full pl-12 pr-4 py-3 bg-slate-800/50 border border-slate-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
                  />
                </div>
              </div>
            </div>

            {/* Additional Info Dropdown */}
            <div className="space-y-4">
              <label className="block text-sm font-semibold text-gray-300 uppercase tracking-wider">
                Additional Information
              </label>
              <div className="relative">
                <select
                  value={additionalInfo}
                  onChange={(e) => setAdditionalInfo(e.target.value)}
                  className="w-full pl-4 pr-10 py-3 bg-slate-800/50 border border-slate-600 rounded-lg text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all appearance-none cursor-pointer"
                >
                  <option value="">Select additional information to include</option>
                  <option value="projects">Featured Projects</option>
                  <option value="certifications">Certifications</option>
                  <option value="achievements">Achievements & Awards</option>
                  <option value="skills">Technical Skills</option>
                  <option value="experience">Work Experience</option>
                  <option value="education">Education Details</option>
                </select>
                <ChevronDown className="absolute right-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400 pointer-events-none" />
              </div>
            </div>

            {/* Generate Button */}
            <div className="pt-8 text-center">
              <button
                onClick={handleGenerate}
                className="inline-flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-semibold rounded-xl transition-all transform hover:scale-105 focus:ring-4 focus:ring-purple-500/30 shadow-lg"
              >
                <Sparkles className="h-5 w-5" />
                Generate Portfolio
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Right Sidebar */}
      <div className={`${sidebarOpen ? 'w-80 bg-slate-800/50 backdrop-blur-sm' : 'w-16 bg-transparent'} transition-all duration-300 border-l ${sidebarOpen ? 'border-slate-700/50' : 'border-transparent'} flex-shrink-0 lg:relative absolute right-0 z-20 h-full`}>
        <div className={`p-4 flex items-center ${sidebarOpen ? 'justify-between border-b border-slate-700/50' : 'justify-center'} ${sidebarOpen ? 'bg-slate-800/50' : 'bg-transparent'}`}>
          {sidebarOpen ? (
            <>
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                <Sparkles className="h-6 w-6 text-purple-400" />
                Portfolio Maker
              </h2>
              <div className="flex items-center gap-2">
                {/* Desktop Profile Dropdown */}
                <div className="hidden lg:block relative">
                  <button 
                    onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
                    className="w-8 h-8 bg-gradient-to-r from-purple-600 to-pink-600 rounded-full flex items-center justify-center hover:from-purple-700 hover:to-pink-700 transition-all focus:ring-2 focus:ring-purple-500/50"
                  >
                    <User className="h-4 w-4 text-white" />
                  </button>
                  
                  {profileDropdownOpen && (
                    <div className="absolute right-0 mt-2 w-48 bg-slate-800/95 backdrop-blur-sm border border-slate-700/50 rounded-lg shadow-xl z-30">
                      <div className="py-2">
                        <button 
                          className="w-full px-4 py-2 text-left text-gray-300 hover:bg-slate-700/50 transition-colors flex items-center gap-3"
                          onClick={() => setProfileDropdownOpen(false)}
                        >
                          <User className="h-4 w-4" />
                          Profile
                        </button>
                        <button 
                          className="w-full px-4 py-2 text-left text-gray-300 hover:bg-slate-700/50 transition-colors flex items-center gap-3"
                          onClick={() => setProfileDropdownOpen(false)}
                        >
                          <Settings className="h-4 w-4" />
                          Settings
                        </button>
                      </div>
                    </div>
                  )}
                </div>
                
                <button 
                  onClick={() => setSidebarOpen(false)}
                  className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors text-gray-300"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
            </>
          ) : (
            <button 
              onClick={() => setSidebarOpen(true)}
              className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors text-gray-300"
            >
              <Menu className="h-5 w-5" />
            </button>
          )}
        </div>
        
        <div className={`${sidebarOpen ? 'block' : 'hidden'} p-4 space-y-4 bg-slate-800/50 backdrop-blur-sm`}>
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider">Quick Actions</h3>
            <div className="space-y-1">
              <div className="p-3 bg-purple-600/20 border border-purple-500/30 rounded-lg text-purple-300 text-sm">
                New Portfolio
              </div>
              <div className="p-3 hover:bg-slate-700/30 rounded-lg text-gray-400 text-sm cursor-pointer transition-colors">
                My Portfolios
              </div>
              <div className="p-3 hover:bg-slate-700/30 rounded-lg text-gray-400 text-sm cursor-pointer transition-colors">
                Templates
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default newProfilePage;