{
  description = "A very basic flake";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs?ref=nixos-unstable";
    utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      nixpkgs,
      utils,
      ...
    }:
    utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = import nixpkgs {
          inherit system;
        };
      in
      {
        apps = rec {
          build = utils.lib.mkApp { 
            drv = pkgs.writeShellScriptBin "hugo-build" ''
              ${pkgs.hugo}/bin/hugo --gc --minify $@
            '';
          };
          serve = utils.lib.mkApp {
            drv = pkgs.writeShellScriptBin "hugo-serve" ''
              ${pkgs.hugo}/bin/hugo server $@
            '';
          };
          default = serve;
        };

        devShells.default = pkgs.mkShell {
          buildInputs = [ pkgs.hugo ];
        };
      }
    );
}
