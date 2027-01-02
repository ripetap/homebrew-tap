# typed: false
# frozen_string_literal: true

class Xu < Formula
  desc "Systems language with inferred ownership, zero GC, and M:N concurrency"
  homepage "https://xulang.org"
  version "0.21.16"
  license :cannot_represent

  on_macos do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.16/xu-v0.21.16-macos-arm64.tar.gz"
      sha256 "34c6429a2f70620c208c475a1acdb95004014b004a8d2d19c33c4c6cca8ce004"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.16/xu-v0.21.16-macos-x64.tar.gz"
      sha256 "ff363aa7ba05f7aaa0b10e33b72120d332b0322a03078e570f625eb8b1e2bced"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/ripetap/xu/releases/download/v0.21.16/xu-v0.21.16-linux-arm64.tar.gz"
      sha256 "acef2d94eaf9f62993767611df16d9bb53af6c54a715d76b54bd8fbd461770e5"
    end

    on_intel do
      url "https://github.com/ripetap/xu/releases/download/v0.21.16/xu-v0.21.16-linux-x64.tar.gz"
      sha256 "44e7eeb7584e1f028fc754d5b0d00a3e2a81eeb2a6f8aeb3afdef9bffd94580e"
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
