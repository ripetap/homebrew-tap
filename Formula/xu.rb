# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.7"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.7/xu-v0.21.7-macos-arm64.tar.gz"
      sha256 "7aea39601b8cf78e07c64af8b1eda4218e2e8b5ba1c47eedc25d0dc88c20c05e"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.7/xu-v0.21.7-macos-x64.tar.gz"
      sha256 "012e7636eb4536f45401198af4b4eb2b5a92266d1ff3b3e274fcf43dff061578"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.7/xu-v0.21.7-linux-arm64.tar.gz"
      sha256 "bcb8de9c80d40deccfb387230b33a23553afa9a8cb3c5992b93a2dc056ce8af6"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.7/xu-v0.21.7-linux-x64.tar.gz"
      sha256 "94c3978c914970824cde50e55b5f4d5473491c0a127cacc58d6ba931be640043"
    end
  end

  def install
    libexec.install "bin", "src", "packages", "include", "VERSION", "TARGET", "bundle.json"
    %w[editors examples env.sh].each { |entry| libexec.install entry if File.exist?(entry) }
    doc.install "README.md" if File.exist?("README.md")
    doc.install "LICENSE" if File.exist?("LICENSE")
    include.install_symlink libexec/"include/xu_native.h" if (libexec/"include/xu_native.h").exist?
    %w[xu xu-desktop xu-doc xu-doctor xu-fmt xu-lsp xu-map xu-native xu-phone xu-setup xu-update xu-xacp].each do |tool|
      tool_path = libexec/"bin"/tool
      bin.write_exec_script tool_path if tool_path.exist?
    end
  end

  def caveats
    <<~EOS
      For Homebrew-managed installations, upgrade with `brew upgrade ripetap/tap/xu` instead of `xu update`.
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/xu --version")
  end
end
